# Spec Delta

## MODIFIED Requirements

### Requirement: Text length limit
Album names, artists and track titles SHALL hold up to 30 characters. Longer input SHALL be cut to its first 30 characters.

#### Scenario: Long name is shortened
- **WHEN** the user adds an album named `THE RISE AND FALL OF ZIGGY STARDUST` and then shows it with `S`
- **THEN** its name appears as `THE RISE AND FALL OF ZIGGY STA`

#### Scenario: Long artist is shortened
- **WHEN** the user adds an album by `ORCHESTRAL MANOEUVRES IN THE DARK` and then shows it with `S`
- **THEN** its artist appears as `ORCHESTRAL MANOEUVRES IN THE D`

### Requirement: Catalogue limit
The catalogue SHALL hold at most 20 albums. When it is full, `A` SHALL show `CATALOGUE FULL` and ask for nothing.

#### Scenario: Adding to a full catalogue
- **WHEN** 20 albums have been added and the user types `A`
- **THEN** the screen shows `CATALOGUE FULL` and the `>` prompt, with no `NAME?` prompt

## ADDED Requirements

### Requirement: Track count limit
An album SHALL hold at most 20 tracks. After the 20th track the program SHALL show `ALBUM FULL` and finish adding the album without asking for more tracks.

#### Scenario: Last track ends entry
- **WHEN** the user enters 20 track titles while adding an album
- **THEN** the screen shows `ALBUM FULL`, then `ADDED ALBUM n`, with no 21st track prompt

## REMOVED Requirements

### Requirement: Track limit
**Reason**: Its scenario, "Twelfth track ends entry", names the old limit, and OpenSpec can't rename a scenario in a MODIFIED block.
**Migration**: Replaced by "Track count limit" (20 tracks), whose scenario name doesn't depend on the number.
