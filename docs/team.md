# Ten-person team handoff

Open the [GitHub team board](https://github.com/users/zoghby-ctrl/projects/4/views/1) to track status. The repository and project are private. The project owner can grant teammates access to both when their GitHub usernames are available. Each issue has its own checklist and evidence requirements.

| Slot | Workstream | Owner | Milestone | Depends on |
|---|---|---|---|---|
| 01 | [Game and desktop controls](https://github.com/zoghby-ctrl/ai-pacman-esp32/issues/1) | Unassigned | M1 | — |
| 02 | [BFS and DFS evidence](https://github.com/zoghby-ctrl/ai-pacman-esp32/issues/2) | Unassigned | M1 | — |
| 03 | [DLS and UCS evidence](https://github.com/zoghby-ctrl/ai-pacman-esp32/issues/3) | Unassigned | M1 | — |
| 04 | [Search comparison and display](https://github.com/zoghby-ctrl/ai-pacman-esp32/issues/4) | Unassigned | M2 | 02, 03 |
| 05 | [Breadboard, parts and electrical checks](https://github.com/zoghby-ctrl/ai-pacman-esp32/issues/5) | Unassigned | M1 | — |
| 06 | [ESP32 firmware bench validation](https://github.com/zoghby-ctrl/ai-pacman-esp32/issues/6) | Unassigned | M1 | 05 |
| 07 | [USB integration and recovery](https://github.com/zoghby-ctrl/ai-pacman-esp32/issues/7) | Unassigned | M2 | 01, 06 |
| 08 | [Clean setup and regression QA](https://github.com/zoghby-ctrl/ai-pacman-esp32/issues/8) | Unassigned | M2 | 04, 07 |
| 09 | [Demo script and evidence](https://github.com/zoghby-ctrl/ai-pacman-esp32/issues/9) | Unassigned | M3 | 04, 07 |
| 10 | [Release and team handoff](https://github.com/zoghby-ctrl/ai-pacman-esp32/issues/10) | Unassigned | M3 | 08, 09 |

## Milestone gates

- [M1 · Verify subsystems](https://github.com/zoghby-ctrl/ai-pacman-esp32/milestone/1) ends when the desktop game, algorithm fixtures, wiring and flashed firmware pass their independent checks. Slots 01, 02, 03 and 05 can start in parallel. Slot 06 can validate the build and flash an unwired board while slot 05 completes electrical checks.
- [M2 · Integrate and qualify](https://github.com/zoghby-ctrl/ai-pacman-esp32/milestone/2) ends after the team runs the controller and software together, verifies reconnect and completes a clean setup on the demo laptop.
- [M3 · Rehearse and deliver](https://github.com/zoghby-ctrl/ai-pacman-esp32/milestone/3) ends after the team rehearses the live and fallback paths, captures the evidence and tags the verified demo commit.

The milestones follow this order. The team can add due dates once the course demo date is known.

Move the card to In Progress when work starts. Put verification evidence in the issue, using a pull request for source or documentation changes. Request review from a second teammate. Close the issue after the checklist and prerequisite issues are complete.
