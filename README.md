---
license: cc-by-4.0
pretty_name: Measured server requirements of self-hosted software
language:
  - en
tags:
  - self-hosting
  - server-requirements
  - benchmark
  - memory
  - cpu
  - docker
size_categories:
  - n<1K
configs:
  - config_name: default
    data_files:
      - split: train
        path: data/measurements.csv
---

# Measured server requirements of self-hosted software

The real working memory, CPU and disk of self-hosted applications, measured on a bench at idle, under light use and under sustained use, with the memory to plan for the whole server and the smallest server size validated by a replay.

Every measurement carries the version of the application, its image digest, the date and the version of the method. The figures are the ones published at **[stileex.xyz/en/apps](https://stileex.xyz/en/apps)**, where each application has its page.

## What is measured

- **Three profiles**: idle (installed, no data), light use (10 simulated users or the application's own unit) and sustained use (50, or the number in the application's protocol), each after a reference dataset, played by k6 from another server.
- **At least two independent runs per profile**, each from a clean snapshot with a fresh installation; a third run when the two differ by more than 10% on a central value. The median and the range (lowest to highest) are published.
- **Working memory**: memory in use minus the inactive file cache, read once per second in cgroup v2, for every service of the application and for the whole server (system and Docker included). CPU in vCPU. Disk reads and writes of the server's file system.
- **Memory to plan**: the highest working memory peak of the whole server, over every run, the first start and the build on the server when there is one, plus 25%.
- **Smallest validated size**: the smallest size of a neutral scale (memory of 512 MiB, 1, 2, 4, 8 or 16 GiB; 1, 2, 4 or 8 vCPU) that holds the memory to plan, with CPU under 70% of its vCPU, validated by a replay of the sustained profile on a server cut to that size.

The full method, versioned: **[stileex.xyz/en/method](https://stileex.xyz/en/method)**.

## Files

| File | Content |
|---|---|
| `data/measurements.json` | every current measurement, whole, as the bench published it |
| `data/measurements.csv` | one row per application and profile, with the figures most read |

Columns of `measurements.csv`:

| Column | Content |
|---|---|
| `application` | identifier of the application, the one of its page: `https://stileex.xyz/en/apps/{application}` |
| `version` | version measured |
| `date` | date of the measurement |
| `method` | version of the method |
| `profile` | `idle`, `light` or `sustained` |
| `working_memory_median_bytes` | working memory of the application, median |
| `working_memory_peak_bytes` | working memory of the application, peak |
| `cpu_p95_vcpu` | CPU of the application, 95th percentile, in vCPU |
| `memory_to_plan_bytes` | memory to plan for the whole server, for that profile; the memory to plan of the application is the highest of its profiles |
| `validated_vcpu` | vCPU of the smallest validated size |
| `validated_memory_mib` | memory of the smallest validated size, in MiB |
| `bench_server` | server of the bench |
| `on_simafri_plan` | Simafri plan that holds the application |
| `on_simafri_vcpu` | vCPU of that plan |
| `on_simafri_memory_gb` | memory of that plan, in GB |
| `on_simafri_disk_gb` | disk of that plan, in GB |
| `on_simafri_self_managed_url` | page of that plan, self-managed |
| `on_simafri_managed_url` | page of that plan, managed |
| `simulated_users` | users simulated at the same time under that profile, `0` at idle |
| `dataset_size` | size of the reference dataset loaded before the load, in `dataset_unit`, `0` when the profile has none |
| `dataset_unit` | unit of the reference dataset, such as `post`, `invoice` or `message` |

`measurements.json` keeps the field names of the bench, in French. The main ones: `nom` (name), `banc` (bench: system, versions of Docker, Compose and k6), `images` (container images with their digest), `profils` (the three profiles, each figure with its median, lowest and highest value and its number of runs), `memoire_a_prevoir_octets` (memory to plan, in bytes), `taille` (smallest validated size), `ecarts` (what the bench sets differently from the default installation), `historique` (earlier measurements).

The same data is served live by the API (`GET https://api.stileex.xyz/v1/apps`, `/v1/apps/{slug}`) and by the MCP server `xyz.stileex/measured-requirements` (`https://mcp.stileex.xyz/mcp/requirements`), with no key.

## About Stileex

Stileex publishes the measured server requirements of self-hosted software: the RAM, CPU and disk each application really uses, measured on a bench, and the smallest server it was validated on. Every figure carries the application version, the date and the method version, and the data is open, through its pages, a public API and an MCP server that AI assistants can call.

Measured and validated on a [Simafri VPS Pro](https://www.simafri.com/en/vps/), and each page names the Simafri plan that holds the application.

Website: https://stileex.xyz · Contact: contact@stileex.xyz

## License and citation

Under the **CC BY 4.0** license: you may reuse the data, citing Stileex and linking to the page of the application.

> Stileex, "Measured server requirements of self-hosted software", Zenodo, https://doi.org/10.5281/zenodo.25550822, https://stileex.xyz/en/apps

This DOI always leads to the latest version; each version published here has its own.

## Updates

A new measurement is made at every major or minor version of an application, and at least once a year. Each earlier measurement stays published on the page of its application. This repository is refreshed from the platform every week by `scripts/sync.sh`, which publishes the new files only when they pass `scripts/check.py`.
