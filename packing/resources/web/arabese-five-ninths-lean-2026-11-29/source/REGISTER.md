# Palomar registration

Palomar registered version 1 on 29 November 2026. Its source is the fixed commit below. The default branch also carries later publication metadata. [Registry entry](https://palomar-registry.org/entry?id=PALOMAR-2026-11-29-000043&version=1) · [Verified source](https://github.com/ArabesE/unit-square-packing-palomar/tree/b92c5a595de7f10a4e57f6e8cafd817c98ddf707)

| Field | Registered source |
| --- | --- |
| GitHub repository | `ArabesE/unit-square-packing-palomar` |
| Commit | `b92c5a595de7f10a4e57f6e8cafd817c98ddf707` |
| Project path | Repository root |
| Comparator configuration | `comparator.json` (default) |
| Formalization metadata | `formalization.yaml` (default) |

Huilong Bian maintains the formalization. The registered metadata cites the review manuscript that preceded Hexagon v1. The current metadata points to the published paper. [Paper](https://hexagonmath.org/2611.01326v1) · [Metadata at registration](https://github.com/ArabesE/unit-square-packing-palomar/blob/b92c5a595de7f10a4e57f6e8cafd817c98ddf707/formalization.yaml) · [Current metadata](formalization.yaml)

## Reproduce the hosted preflight

Making the repository public triggers a preflight under the maintainer’s authorization to the release agent. To repeat it manually, under **Actions → Palomar mechanical preflight → Run workflow**, select the branch whose head matches the desired SHA and the relationship that applies to the person requesting the check. Confirm the run's commit and inspect its preparation, verification and result artifacts. The workflow calls the official verifier pinned to `351a8fde2398f75215fc3e4ada37061d0ef4f151` in full predictive mode with read-only repository access. Registry intake and its legal declarations are separate steps for the submitter. [Workflow](.github/workflows/palomar-preflight.yml) · [Preflight history](https://github.com/ArabesE/unit-square-packing-palomar/actions/workflows/palomar-preflight.yml)
