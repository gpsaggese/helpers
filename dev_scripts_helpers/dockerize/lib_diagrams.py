"""
Render a batch of diagrams in a single container.

Starting a container takes much longer than rendering one diagram, so all the
diagrams are rendered by one script in one container. Each job has its own work
dir with the input, the job script, the log, and the exit status.

A `<image>.hash` file next to each image records what the image was rendered
from, so that the unchanged diagrams are not rendered again.

Import as:

import dev_scripts_helpers.dockerize.lib_diagrams as dshdlidi
"""

import dataclasses
import hashlib
import logging
import os
import shlex
import shutil
import tempfile
from typing import List, Tuple

import helpers.hdbg as hdbg
import helpers.hdocker as hdocker
import helpers.hio as hio
import helpers.hprint as hprint

import dev_scripts_helpers.dockerize.lib_latex as dshdlila

_LOG = logging.getLogger(__name__)

# Diagram types that need a TeX installation.
TEX_CODE_TYPES = ("tikz", "latex", "raw_latex")
# Diagram types that can be rendered in a batch.
BATCH_CODE_TYPES = ("graphviz", "svg") + TEX_CODE_TYPES

# Dir, relative to the current dir, storing the work dirs of the batches.
_WORK_DIR = "tmp.render_images"

# Version pins for tools.
_ALPINE_VERSION = "3.23"

# Small image, for Graphviz and SVG diagrams only.
_SMALL_CONTAINER_PREFIX = "tmp.diagrams"
_SMALL_DOCKERFILE = rf"""
FROM alpine:{_ALPINE_VERSION}

RUN apk add --no-cache bash graphviz rsvg-convert
"""

# TeX image, which also renders Graphviz and SVG diagrams, so that a batch with
# TeX diagrams needs only one container.
_TEX_CONTAINER_PREFIX = "tmp.diagrams_tex"
_TEX_DOCKERFILE = rf"""
FROM {dshdlila.TEXLIVE_FULL_IMAGE}

RUN apk add --no-cache bash graphviz imagemagick ghostscript rsvg-convert
"""


# #############################################################################
# RenderJob
# #############################################################################


@dataclasses.dataclass(frozen=True)
class RenderJob:
    """
    Diagram to render into an image.

    :param code_type: type of diagram, one of `BATCH_CODE_TYPES`
    :param code_txt: complete code of the diagram, e.g., a full LaTeX document
        for TikZ
    :param out_img_path: path to the image to create
    :param output_format: format of the image, e.g., "png"
    :param dpi: resolution of the image
    :param source: where the diagram comes from, used to report errors, e.g.,
        "paper.tex: diagram 2"
    """

    code_type: str
    code_txt: str
    out_img_path: str
    output_format: str
    dpi: int
    source: str = ""


# #############################################################################
# Image hashes
# #############################################################################

# Why not `@hcacsimp.simple_cache`:
# - It does lookup, computation, and store in a single call. Batch rendering
#   must find all the misses first, render them in one container, and only then
#   record the ones that succeeded.
# - A hit only means that the arguments were already seen, not that the image on
#   disk still comes from them. E.g., render diagram A, then B, then A into the
#   same file: the call for A hits the cache, but the file still shows B.
#
# Instead, `<image>.hash` stores the hash of the inputs of the image currently
# on disk:
# - An image is up to date only if it exists and its hash file matches.
# - The old hash is removed before the image is overwritten and the new one is
#   saved only on success, so a failed or interrupted rendering is retried.


def get_render_hash(items: List[str]) -> str:
    """
    Compute the hash of all the inputs that determine a rendered image.

    :param items: inputs of the rendering, e.g., the code, the format, and the
        name of the container image
    :return: hash of the inputs
    """
    hasher = hashlib.sha256()
    for item in items:
        data = item.encode()
        # Include the length, so that moving text across items changes the hash.
        hasher.update(f"{len(data)}:".encode())
        hasher.update(data)
    return hasher.hexdigest()


def _get_hash_file_path(out_img_path: str) -> str:
    """
    Get the path of the file storing the hash of an image.
    """
    return f"{out_img_path}.hash"


def is_image_up_to_date(out_img_path: str, render_hash: str) -> bool:
    """
    Check whether an image exists and was rendered from the same inputs.

    :param out_img_path: path to the image
    :param render_hash: hash of the current inputs of the rendering
    :return: whether the image doesn't need to be rendered again
    """
    hash_file_path = _get_hash_file_path(out_img_path)
    is_up_to_date = (
        os.path.exists(out_img_path)
        and os.path.exists(hash_file_path)
        and hio.from_file(hash_file_path).strip() == render_hash
    )
    return is_up_to_date


def save_image_hash(out_img_path: str, render_hash: str) -> None:
    """
    Record the hash of the inputs an image was rendered from.

    :param out_img_path: path to the image
    :param render_hash: hash of the inputs of the rendering
    """
    hio.to_file(_get_hash_file_path(out_img_path), render_hash)


def remove_image_hash(out_img_path: str) -> None:
    """
    Forget the hash of an image, before the image is overwritten.

    An interrupted overwrite can leave a partial image, which must not match.

    :param out_img_path: path to the image
    """
    hash_file_path = _get_hash_file_path(out_img_path)
    if os.path.exists(hash_file_path):
        os.remove(hash_file_path)


# #############################################################################
# Batch rendering
# #############################################################################


def _select_container(jobs: List[RenderJob]) -> Tuple[str, str]:
    """
    Select the container able to render all the jobs.

    The choice depends on all the diagrams, not only on the ones to render, so
    that all the diagrams of a document are rendered by the same tools.

    :param jobs: all the jobs of the batch
    :return: prefix of the container image and its Dockerfile
    """
    needs_tex = any(job.code_type in TEX_CODE_TYPES for job in jobs)
    if needs_tex:
        return _TEX_CONTAINER_PREFIX, _TEX_DOCKERFILE
    return _SMALL_CONTAINER_PREFIX, _SMALL_DOCKERFILE


def _get_pending_jobs(
    jobs: List[RenderJob], image_name: str, *, force_rebuild: bool = False
) -> List[Tuple[RenderJob, str]]:
    """
    Find the jobs whose image is missing or stale.

    :param jobs: all the jobs of the batch
    :param image_name: name of the container image rendering the batch
    :param force_rebuild: render all the jobs
    :return: jobs to render, each with the hash of its inputs
    """
    pending_jobs = []
    for job in jobs:
        render_hash = get_render_hash(
            [
                job.code_type,
                job.code_txt,
                job.output_format,
                str(job.dpi),
                image_name,
            ]
        )
        if force_rebuild or not is_image_up_to_date(
            job.out_img_path, render_hash
        ):
            pending_jobs.append((job, render_hash))
    return pending_jobs


def _get_job_script(
    job: RenderJob, in_file_path: str, out_file_path: str, job_dir: str
) -> str:
    """
    Build the shell script rendering one job.

    All the paths are paths inside the container.

    :param job: job to render
    :param in_file_path: path to the file with the code of the diagram
    :param out_file_path: path to the image to create
    :param job_dir: work dir of the job
    :return: content of the script
    """
    in_path = shlex.quote(in_file_path)
    out_path = shlex.quote(out_file_path)
    if job.code_type == "graphviz":
        if job.output_format == "pdf":
            # `dot -T pdf` adds a page margin, which changes the aspect ratio of
            # the figure, so go through SVG.
            svg_path = shlex.quote(os.path.join(job_dir, "output.svg"))
            cmds = [
                f"dot -T svg -o {svg_path} {in_path}",
                f"rsvg-convert -f pdf -o {out_path} {svg_path}",
            ]
        else:
            cmds = [
                (
                    f"dot -T {job.output_format} -Gdpi={job.dpi}"
                    f" -o {out_path} {in_path}"
                )
            ]
    elif job.code_type == "svg":
        hdbg.dassert_in(
            job.output_format,
            ["png", "pdf"],
            "SVG diagrams only support PNG and PDF formats",
        )
        # The resolution is meaningless for a vector format.
        dpi_opts = ""
        if job.output_format == "png":
            dpi_opts = f"-d {job.dpi} -p {job.dpi} "
        cmds = [
            (
                f"rsvg-convert {dpi_opts}-f {job.output_format}"
                f" -o {out_path} {in_path}"
            )
        ]
    elif job.code_type in TEX_CODE_TYPES:
        hdbg.dassert_in(
            job.output_format,
            ["png", "pdf"],
            "TeX diagrams only support PNG and PDF formats",
        )
        # The input is `input.tex`, so `pdflatex` creates `input.pdf`.
        pdf_path = shlex.quote(os.path.join(job_dir, "input.pdf"))
        cmds = [
            (
                "pdflatex -interaction=nonstopmode -halt-on-error"
                " -shell-escape"
                f" -output-directory={shlex.quote(job_dir)} {in_path}"
            )
        ]
        if job.output_format == "pdf":
            cmds.append(f"cp {pdf_path} {out_path}")
        else:
            cmds.append(
                f"magick -density {job.dpi} -quality 95 {pdf_path} {out_path}"
            )
    else:
        raise ValueError(f"Invalid code_type='{job.code_type}'")
    script = "\n".join(["set -e"] + cmds) + "\n"
    return script


def _get_num_parallel_jobs(num_threads: str) -> str:
    """
    Convert the number of threads into the number of jobs run by `xargs`.

    :param num_threads: "serial", "-1" for all the CPUs of the container, or a
        positive number
    :return: value of `xargs -P`
    """
    if num_threads == "serial":
        num_jobs = "1"
    elif num_threads == "-1":
        # Evaluated in the container, which can have fewer CPUs than the host.
        num_jobs = "$(nproc)"
    else:
        hdbg.dassert(
            num_threads.isdigit() and int(num_threads) > 0,
            "num_threads must be 'serial', -1, or a positive number, not '%s'",
            num_threads,
        )
        num_jobs = num_threads
    return num_jobs


def _get_batch_script(job_dirs: List[str], num_threads: str) -> str:
    """
    Build the shell script running all the jobs.

    Every job runs, even if a previous one failed.

    :param job_dirs: work dirs of the jobs, as paths inside the container
    :param num_threads: see `_get_num_parallel_jobs()`
    :return: content of the script
    """
    job_dirs_as_str = " ".join(shlex.quote(job_dir) for job_dir in job_dirs)
    num_jobs = _get_num_parallel_jobs(num_threads)
    # Each job writes its own log and status, so jobs don't share any output.
    # `$1` is the work dir of the job.
    run_job = 'bash "$1/job.sh" > "$1/log.txt" 2>&1; echo $? > "$1/status.txt"'
    script = (
        f"printf '%s\\0' {job_dirs_as_str} |"
        f" xargs -0 -n 1 -P {num_jobs} bash -c '{run_job}' _\n"
    )
    return script


def _run_container(
    batch_script_path: str,
    container_prefix: str,
    dockerfile: str,
    *,
    force_rebuild: bool = False,
    use_sudo: bool = False,
) -> None:
    """
    Run the batch script in a container.

    :param batch_script_path: path of the batch script inside the container
    :param container_prefix: prefix of the container image
    :param dockerfile: Dockerfile of the container image
    :param force_rebuild: whether to force rebuild the Docker container
    :param use_sudo: whether to use sudo for Docker commands
    """
    container_image = hdocker.build_container_image(
        container_prefix, dockerfile, force_rebuild, use_sudo
    )
    _, _, _, callee_mount_path, mount = hdocker.get_docker_mount_context()
    hdocker.build_and_run_docker_cmd(
        use_sudo,
        callee_mount_path,
        mount,
        container_image,
        dockerfile,
        f"bash {shlex.quote(batch_script_path)}",
        "system",
        override_entrypoint=True,
        wrap_in_bash=True,
    )


def _convert_to_container_path(file_path: str) -> str:
    """
    Convert a path on the caller filesystem to a path inside the container.
    """
    (
        is_caller_host,
        use_sibling_container_for_callee,
        caller_mount_path,
        callee_mount_path,
        _,
    ) = hdocker.get_docker_mount_context()
    container_path = hdocker.convert_caller_to_callee_docker_path(
        os.path.abspath(file_path),
        caller_mount_path,
        callee_mount_path,
        check_if_exists=False,
        is_input=False,
        is_caller_host=is_caller_host,
        use_sibling_container_for_callee=use_sibling_container_for_callee,
    )
    return container_path


def _get_job_output_path(job: RenderJob, job_dir: str) -> str:
    """
    Get the path of the image rendered by a job inside its work dir.

    The image is moved to its destination only on success, so that a failure
    keeps the previous image.
    """
    return os.path.join(job_dir, f"output.{job.output_format}")


def _prepare_job_dir(job: RenderJob, job_dir: str) -> None:
    """
    Create the work dir of a job with its input and its script.

    :param job: job to render
    :param job_dir: work dir to create
    """
    hio.create_dir(job_dir, incremental=True)
    # Save the code of the diagram.
    ext = ".tex" if job.code_type in TEX_CODE_TYPES else ".txt"
    in_file_path = os.path.join(job_dir, f"input{ext}")
    hio.to_file(in_file_path, job.code_txt)
    # Save the script of the job.
    script = _get_job_script(
        job,
        _convert_to_container_path(in_file_path),
        _convert_to_container_path(_get_job_output_path(job, job_dir)),
        _convert_to_container_path(job_dir),
    )
    hio.to_file(os.path.join(job_dir, "job.sh"), script)


def _check_results(
    pending_jobs: List[Tuple[RenderJob, str]], job_dirs: List[str]
) -> None:
    """
    Move the rendered images to their destination and report all the failed
    jobs.

    :param pending_jobs: jobs that were run, each with the hash of its inputs
    :param job_dirs: work dirs of the jobs
    """
    errors = []
    for (job, render_hash), job_dir in zip(pending_jobs, job_dirs):
        status_file_path = os.path.join(job_dir, "status.txt")
        status = ""
        if os.path.exists(status_file_path):
            status = hio.from_file(status_file_path).strip()
        job_output_path = _get_job_output_path(job, job_dir)
        if status == "0" and os.path.exists(job_output_path):
            hio.create_dir(
                os.path.dirname(os.path.abspath(job.out_img_path)),
                incremental=True,
            )
            # Remove the old hash first, in case of an interruption.
            remove_image_hash(job.out_img_path)
            shutil.move(job_output_path, job.out_img_path)
            save_image_hash(job.out_img_path, render_hash)
            continue
        log_file_path = os.path.join(job_dir, "log.txt")
        log_tail = ""
        if os.path.exists(log_file_path):
            # TeX logs are not always valid UTF-8.
            log_txt = hio.from_file(log_file_path, encoding="latin-1")
            log_tail = "\n".join(log_txt.rstrip().split("\n")[-20:])
        errors.append(
            f"Failed to render '{job.source}' into '{job.out_img_path}' "
            f"(status='{status}', log='{log_file_path}'):\n{log_tail}"
        )
    if errors:
        errors_as_str = "\n".join(errors)
        raise RuntimeError(
            f"Failed to render {len(errors)} diagrams:\n{errors_as_str}"
        )


def run_dockerized_render_batch(
    jobs: List[RenderJob],
    *,
    force_rebuild: bool = False,
    use_sudo: bool = False,
    num_threads: str = "serial",
) -> None:
    """
    Render in one container the jobs whose image is missing or stale.

    No container is started if all the images are up to date.

    :param jobs: all the diagrams to render
    :param force_rebuild: rebuild the container image and render all the jobs
    :param use_sudo: whether to use sudo for Docker commands
    :param num_threads: number of jobs to run in parallel, see
        `_get_num_parallel_jobs()`
    """
    _LOG.debug(hprint.func_signature_to_str("jobs"))
    # Fail early on an invalid value, even if there is nothing to render.
    _get_num_parallel_jobs(num_threads)
    if not jobs:
        return
    container_prefix, dockerfile = _select_container(jobs)
    image_name, _ = hdocker.get_container_image_name(
        container_prefix, dockerfile
    )
    pending_jobs = _get_pending_jobs(
        jobs, image_name, force_rebuild=force_rebuild
    )
    _LOG.info(
        "Rendering %d diagrams out of %d (the others are up to date)",
        len(pending_jobs),
        len(jobs),
    )
    if not pending_jobs:
        return
    # Prepare one work dir per job in a new dir, so that concurrent runs don't
    # interfere.
    hio.create_dir(_WORK_DIR, incremental=True)
    batch_dir = tempfile.mkdtemp(prefix="batch.", dir=_WORK_DIR)
    job_dirs = []
    for idx, (job, _) in enumerate(pending_jobs):
        job_dir = os.path.join(batch_dir, str(idx))
        _prepare_job_dir(job, job_dir)
        job_dirs.append(job_dir)
    batch_script_path = os.path.join(batch_dir, "batch.sh")
    batch_script = _get_batch_script(
        [_convert_to_container_path(job_dir) for job_dir in job_dirs],
        num_threads,
    )
    hio.to_file(batch_script_path, batch_script)
    # Run all the jobs.
    _run_container(
        _convert_to_container_path(batch_script_path),
        container_prefix,
        dockerfile,
        force_rebuild=force_rebuild,
        use_sudo=use_sudo,
    )
    # The work dirs are kept on failure, to debug.
    _check_results(pending_jobs, job_dirs)
    shutil.rmtree(batch_dir)
