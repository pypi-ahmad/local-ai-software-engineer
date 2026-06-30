# FAQ

## Is code sent to cloud?

No by default. Platform targets local Ollama runtime.

## Can I use remote providers?

Not enabled by default in this build. Can be added behind settings.

## Why single-user auth first?

Reduces complexity while keeping hardened command/audit controls for local power-user workflow.

## Can I clear memory?

Yes: `POST /api/v1/memory/clear` with chosen scope.
