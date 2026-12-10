# BACKLOG

## Cache (BACKLOG)

### [ ] Add a mode --cache_mode TRACE_CACHE
- to show the behavior of the cache (e.g., warning when there are cache hits),
  maybe different colors

### [ ] Create unit tests from the cache

- Run a test_generator.py with a command
  ./dev_scripts_helpers/coding_tools/build_call_graph.py --input dev_scripts_helpers/scraping/download_link_articles.py
  1) the cache gets warmed up and saved in the right position (using a command
     line switch)
  2) test code gets generated that in practice runs the command (using the proper
  command line switch)

hcacsimp.add_cache_control_arg(parser)
