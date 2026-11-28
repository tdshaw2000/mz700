# Spec Delta

## MODIFIED Requirements

### Requirement: Quit
The `Q` command SHALL print `GOODBYE` on its own line and then end the program. All albums are lost. What 4T shows after the program ends is outside this requirement.

#### Scenario: Quit returns to 4T
- **WHEN** the user types `Q` and ENTER
- **THEN** the screen shows `GOODBYE`, and the next prompt is 4T's editor `>`, with or without 4T's `Run?` first
