# LG TV spying investigation

Groundwork for a project in 2IC80 Offensive Computer Security (TU/e, 2026–27): what does an LG smart TV send out, what can an attacker on the same network see and change, and do the available mitigations stop it? The target is our own LG 43UR781C0LK (webOS 9.2.1) on our own network.

This contains the work until now showing what we had done to get access to a rootshell on the TV so this will help our analysis.

## Third-party code

Root on the TV comes from [SlopBro](https://github.com/throwaway96/slopbro) (AGPL-3.0), used as published. None of its code is in this repository. `rooting-session/` holds our own scripts that we ran through it.

## Files

| Path | Purpose |
|---|---|
| `rooting-session/rootdiag.sh`, `rootdiag2.sh` | Root diagnostics, served in place of SlopBro's `autoroot.sh` payload to find out why root didn't survive reboot on the machine. |
| `rooting-session/rootcheck/` | Proof-of-root probe: our own runner in place of SlopBro's `main.js`, tried from the Dev Mode shell. It did not execute. |
| `rooting-session/tvroot.py` | Runs commands on the TV's telnet root shell. Used to install the SSH key and start dropbear. |
| `tvsh.py` | Later version of `tvroot.py`: one command in, its output back. |
| `recv.py` | Receives the evidence tarball that the TV pushes to the laptop. |

Addresses in the scripts are lab values.
