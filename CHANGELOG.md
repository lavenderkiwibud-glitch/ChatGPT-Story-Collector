
# Changelog

All notable changes to Story Collector will be documented in this file.

## [0.1.1] — 2026-11-29

### First Public Prototype

### Added

- Scrollable Auto Scroller interface.
- Resizable application window.
- Automatic screen-size detection.
- Persistent window size and position.
- Customizable global keyboard shortcuts.
- Keyboard combination recording.
- Duplicate shortcut detection.
- Individual shortcut disabling.
- Individual and global hotkey resets.
- Confirmation when disabling the emergency stop shortcut.
- Temporary hotkey suspension while editing shortcuts.
- Themed scrollbars.

### Changed

- Redesigned the application layout.
- Header and status information remain visible while scrolling.
- Start, Pause, and Stop controls remain permanently visible.
- Setup instructions reflect customized keyboard shortcuts.
- Improved global hotkey handling.

### Fixed

- Application window exceeding available screen height.
- Inaccessible controls on smaller displays.
- Dependence on fixed function-key shortcuts.
- Automatic scrolling over the application's own window on Windows.

## [0.1.0] — Internal Prototype

### Added

- Python-based Auto Scroller companion application.
- PySide6 graphical interface.
- Adjustable scrolling amount and interval.
- Upward and downward scrolling.
- Scrolling presets.
- Configurable start delay.
- Pause, resume, and emergency stop controls.
- Always-on-top mode.
- Persistent application settings.
- Global keyboard shortcuts.
- JavaScript collector file selection.
- JavaScript and export command clipboard tools.
- Built-in setup instructions.

### Changed

- Replaced the original AutoHotkey-based scrolling workflow with a standalone Python application.

## Original JavaScript Prototype

### Added

- Automatic conversation message collection.
- User and assistant message identification.
- JSON conversation exports.
- Markdown conversation exports.
- Automatic recovery checkpoints.
- Manual checkpoint creation.
- Checkpoint restoration.
- Collection status commands.
- Pause and resume functionality.
- Supported conversation formatting preservation.
