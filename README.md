# Uno Platform factory components

Ready-made parts for AI software factories that work on
[Uno Platform](https://platform.uno) apps.

An AI factory is a team of AI workers that turns a request ("make the Save button
bigger") into a finished pull request. This repository holds parts that any factory
can borrow instead of writing them from scratch: a flow, workers, machines to run
on, a quality grader and a skill. They follow the
[Open Factory Spec](https://github.com/warpdotdev/open-factory-spec) 0.2.0, the open
format behind [Warp Factories](https://www.warp.dev/factories). See
[Status](#status) for what Warp accepts today.

With these parts, every change to an Uno app is:

1. **Made** by an implementer that reads Uno's documentation and runs the app to
   see its change.
2. **Checked on every platform.** One verifier per machine runs the app on desktop
   and the web (Linux), iOS (macOS) and Windows, checks it against the request, and
   takes screenshots. A failed check sends the work back.
3. **Reviewed by a person**, who compares the before and after screenshots before
   the pull request leaves draft.

Here is a factory built from these parts, as [OFS Studio](https://matttanguayuno.github.io/ofs-studio/)
draws it:

![A factory built from these parts: two triggers, five workers, three machines and a grader](docs/example-factory.png)

## Use the parts

**1. Borrow them.** Add `imports/uno.yaml` to your factory:

```yaml
source: matttanguayuno/factory-components
bundles:
  - app-factory
```

**2. Use the flow** in your `factory.yaml`:

```yaml
blueprint:
  extends: uno/app-factory
```

**3. Point the workers at your app.** For each worker, add a small file that
extends it and names your repository, then swap it in. For example,
`workers/implementer/worker.md`:

```markdown
---
extends: uno/implementer
requiredRepos:
  - owner: your-org
    name: your-app
---
```

and in `factory.yaml`:

```yaml
blueprint:
  extends: uno/app-factory
  workers:
    implementer: implementer   # Uno's worker (left) is replaced by yours (right)
```

[`examples/contoso-field`](examples/contoso-field) is a complete factory that does
all three steps.

## What's inside

| Part | What it does |
| --- | --- |
| **Bundles** ([`warp-factory-component-exports.yaml`](warp-factory-component-exports.yaml)) | |
| `app-factory` | Everything below except the weekly update. |
| `build-and-check` | Only the build-and-check loop and what it needs, to put inside your own flow. |
| `weekly-uno-update` | The weekly update job. Needs the `app-factory` flow. |
| **Flows** ([`blueprints/`](blueprints)) | |
| `app-factory` | Triage, build and check on every platform, visual review by a person, hand off. |
| `build-and-check` | Make the change, then check desktop and web, iOS and Windows. Use it as one stage: `extends: uno/build-and-check`. |
| **Workers** ([`workers/`](workers)) | |
| `foreman` | Writes acceptance criteria that a screenshot can confirm, runs the visual review, reports back. Never merges. |
| `implementer` | Makes the change with Uno's documentation (`uno` MCP) and the running app (`uno-app` MCP). |
| `verifier` | Checks the desktop and WebAssembly versions on Linux. |
| `ios-verifier` | Checks the iOS version in the simulator on macOS. |
| `windows-verifier` | Checks the Windows App SDK version on Windows. |
| **Machines** ([`runners/`](runners)) | |
| `linux` | .NET 10 SDK, Uno's tools, WebAssembly tools and a screen for the desktop app. |
| `macos` | macOS 15, with the iOS workload and Uno's tools. |
| `windows` | Windows, with Uno's tools. |
| **Grader** ([`scorers/`](scorers)) | |
| `ui-quality` | Grades each change from the verifiers' screenshots: matches the request, minor issues, or wrong. |
| **Job** ([`automations/`](automations)) | |
| `weekly-uno-update` | Every Monday, moves the app to the latest Uno Platform release and runs the same checks. |
| **Skill** ([`skills/`](skills)) | |
| `uno-app-checks` | How to start the app, check it and take screenshots with [`uno-devserver app`](https://platform.uno/docs/articles/features/devserver-app-commands.html). |

To add your own guidance to a worker without replacing its instructions, set
`params.additional_instructions.text` in your extending worker file.

## Status

An early draft, not yet run end to end.

- Every file is checked against the Open Factory Spec's schemas on each push
  ([`scripts/validate.py`](scripts/validate.py)). The example factory, combined
  with these parts, also passes OFS Studio's cross-file checks.
- **Warp Factories can't borrow these parts yet.** Warp's validator accepts
  `schemaVersion: v1alpha1` (not the spec's `0.2.0`), wants worker roles and code
  forges in capitals (`IMPLEMENT`, `GITHUB`), and resolves `extends` only to Warp's
  own library: it rejects `uno/app-factory` as an invalid hosted reference. Written
  out in full in Warp's format, the example factory passes Warp's validator. For a
  factory that runs on Warp today, see
  [OFS Studio's own factory](https://github.com/matttanguayuno/ofs-studio/tree/main/factory),
  which copies these parts.
- The spec doesn't yet say where a shared flow file goes, so
  `blueprints/<name>.yaml` follows the other public examples.
- The Linux machine's setup comes from Uno's documentation. The macOS and Windows
  machines assume the .NET 10 SDK (and Xcode on macOS) are already installed.

Open questions for the Uno team:

- How a factory's machines sign in to Uno Platform for the App MCP, for example
  with a license stored as a factory secret.
- Whether `uno-devserver app` starts the iOS simulator and the Windows App SDK
  version the way it starts the desktop version.

This repository is expected to move to `unoplatform/factory-components`. When it
does, change `source:` in your import file to match.
