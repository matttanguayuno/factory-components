# Warp's Linux machine for Uno apps

`runners/linux.yaml` runs these scripts while Warp prepares the machine. The machine has your
app repository on it, not this one, so copy this folder into your app repository as
`scripts/warp-runner`.

| File | What it does |
| --- | --- |
| `setup.sh` | Installs the Linux libraries, a virtual screen, the .NET 10 SDK, Uno's DevServer and the WebAssembly tools, and downloads the app's packages. Installs through `sudo`, because Warp runs setup as a regular user. |
| `uno-devserver` | Runs Uno's DevServer with your license, decoded from the Warp secret `UNO_STUDIO_API_KEY`, and starts a screen when there is none. |
| `uno-app-mcp` | Starts Uno's App MCP for a worker, through the whole-number fix, and keeps its log in `/tmp/uno-app-mcp.log` without license details. |
| `mcp-whole-numbers.py` | Turns 914.0 back into 914 in tool calls: Warp sends every number as a decimal, which the App MCP rejects. |

**The license.** In Warp, open Settings, then Secrets, and add `UNO_STUDIO_API_KEY` with your
Uno Platform license encoded as base64. Warp pastes secrets into JSON without escaping them,
and the license contains quotes, so the plain license would break the App MCP's settings.
