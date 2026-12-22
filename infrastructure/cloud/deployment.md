# Optional Azure Container Apps runbook

This is a draft for a future private demo. It has not been deployed. Azure can charge for the registry, network, logging and compute even when the app is idle. The [local demo](../../docs/guides/docker.md) is the free path.

## Before any cloud action

Obtain explicit permission for the subscription, region, cost ceiling, resource creation and image upload. Use only synthetic inputs. The current stateless build lacks authentication, abuse controls and hardened upload isolation. Keep ingress private and restrict access to authorized testers. Review the private network, HTTPS, access policy and logs before sharing an address. A remote deployment sends input to that server.

## Proposed rollout after approval

1. Run the local tests and [container health check](../../docs/guides/docker.md). Record the source revision. Build the same Dockerfile for Linux AMD64, scan the image, tag it with that revision and push it to a private Azure Container Registry. Record the immutable digest.
2. Create or select an Azure Container Apps environment with private connectivity. Set an Azure budget alert and short log retention. Grant the app's managed identity permission to pull only its required image. Do not bake credentials into the image.
3. Create a revision pinned to the digest. Use internal HTTPS ingress targeting port 8765, one CPU and 2 GiB of memory, zero minimum replicas and one maximum replica. A cold start may delay the first response. Configure HTTP startup and readiness probes on `/health` at port 8765. Supply writable temporary storage for multipart processing and keep the application files read-only where supported.
4. From the permitted network, verify `/health`, `/`, `/projects` and `/docs`. Run the synthetic 50% → 75% example, test an invalid file and check that logs contain no document content. Verify an unauthorized client cannot reach the demo. Move traffic only after these checks pass.

## Recovery and cost control

Keep the previous working revision and digest. On failure, route traffic back to it, check health and repeat the synthetic test. For a first deployment with no previous revision, disable ingress and investigate privately. This profile has no user database to restore. Keep versioned application source, manifests and lockfiles separately. After the demo, review incurred costs and seek approval before deleting any resource. Confirm that no billable demo resources remain after approved cleanup.
