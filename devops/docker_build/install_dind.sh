#!/usr/bin/env bash
#
# Install Docker-in-Docker.
#

echo "#############################################################################"
echo "##> $0"
echo "#############################################################################"

set -ex

# From https://www.digitalocean.com/community/tutorials/how-to-install-and-use-docker-on-ubuntu-18-04

# Install the latest version of Docker.
# `https://docs.docker.com/engine/install/ubuntu/`.
sudo apt-get -y update
sudo apt-get -y install ca-certificates
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch="$(dpkg --print-architecture)" signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  "$(. /etc/os-release && echo "$VERSION_CODENAME")" stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get -y update
sudo apt-get -y install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# `docker-compose-plugin` provides `docker compose`.
echo "docker compose version: $(docker compose version)"
