
# ChatGPT Story Collector

![Version](https://img.shields.io/badge/Prototype-v0.1.1-9275e8)
![Platform](https://img.shields.io/badge/Platform-Windows-blue)
![Python](https://img.shields.io/badge/Python-PySide6-yellow)
![JavaScript](https://img.shields.io/badge/JavaScript-Collector-f7df1e)
![License](https://img.shields.io/badge/License-MIT-green)

An unofficial conversation archiving toolkit designed to make saving long ChatGPT conversations easier.

Originally created to preserve lengthy stories written with ChatGPT, Story Collector allows users to collect individual conversations and export them into readable, locally stored files without requesting an account-wide data export.

> **Development Status:** Early Prototype
>
> This project is actively being developed. Bugs, limitations, and compatibility issues are expected.

## Download

Visit the [Releases](../../releases/latest) page to download the latest prototype.

The release package includes both components:

- **AutoScroller.exe** — The Windows companion application.
- **StoryCollector.js** — The JavaScript conversation collector.

Both components are designed to work together.

The executable does not require Python or AutoHotkey to be installed.

## Features

### Story Collector

- Automatically captures conversation messages as they appear.
- Collects both user and assistant messages.
- Exports conversations as JSON.
- Exports conversations as readable Markdown.
- Preserves supported text formatting.
- Preserves headings, bold text, italics, code blocks, lists, and scene dividers.
- Automatically creates recovery checkpoints.
- Supports restoring previous checkpoints.
- Supports pausing and resuming collection.
- Provides message counts and collection status.
- Helps preserve lengthy conversations before reaching conversation limits.

### Auto Scroller

- Standalone Windows application.
- Adjustable scrolling speed and interval.
- Upward and downward scrolling.
- Slow, Balanced, Fast, and Custom presets.
- Configurable start delay.
- Start, pause, resume, and stop controls.
- Customizable global keyboard shortcuts.
- Support for keyboard combinations.
- Duplicate shortcut detection.
- Individual shortcut disabling.
- Always-on-top mode.
- Resizable and scrollable interface.
- Automatically saves settings.
- Remembers window size and position.
- Built-in JavaScript and export command copying.
- Built-in setup instructions.
- Dark interface with lavender accents.

The Auto Scroller can also be used independently of the JavaScript collector.

## Installation

1. Download the latest release ZIP from the Releases page.
2. Extract the ZIP into a folder of your choice.
3. Keep AutoScroller.exe and StoryCollector.js together.
4. Launch AutoScroller.exe.

If the application cannot locate the JavaScript file, use the Select StoryCollector.js button to locate it manually.

Windows may display a security warning because the executable is not digitally signed. Only run software from sources you trust. The source code is available in this repository for inspection.

## How to Collect a Conversation

### Step 1 — Prepare the conversation

Open the ChatGPT conversation you want to archive.

Scroll to the beginning of the conversation, or to the specific point where you want collection to begin.

For the best message ordering, collect conversations from top to bottom.

### Step 2 — Load the JavaScript collector

1. Open the Auto Scroller application.
2. Open your browser's Developer Tools.
3. Select the Console tab.
4. Press F10 or click Copy collector script.
5. Paste the JavaScript into the Console.
6. Press Enter.

Always inspect and understand scripts before executing them in your browser's Developer Tools.

The collector should display its initialization message and current message count.

### Step 3 — Start scrolling

1. Select your preferred scrolling preset.
2. Move your mouse over the ChatGPT conversation area.
3. Press F8 or click Start with the direction set to Down.
4. Allow the conversation to scroll and load its messages.

The JavaScript collector captures messages as they become available on the page.

Slower scrolling is recommended for particularly long conversations or slower computers.

### Step 4 — Finish collection

Once you reach the end of the conversation:

1. Press F9 or click Stop.
2. Return to the Developer Tools Console.
3. Check the collector's message count.
4. Export your conversation.

The Auto Scroller does not currently detect the end of a conversation automatically.

Stopping the Auto Scroller does not stop the JavaScript collector.

## Default Keyboard Shortcuts

| Shortcut | Action |
| --- | --- |
| F6 | Pause or resume scrolling |
| F7 | Scroll upward |
| F8 | Scroll downward |
| F9 | Emergency stop |
| F10 | Copy collector JavaScript |
| F11 | Copy JSON export command |

All shortcuts can be customized or disabled through the application's hotkey settings.

F10 and F11 copy content to your clipboard. They do not automatically execute JavaScript.

## JavaScript Commands

Run these commands inside your browser's Developer Tools Console after loading StoryCollector.js.

### View collection status

```javascript
storyCollector.status();
```

### Export as JSON

```javascript
storyCollector.download();
```

### Export as Markdown

```javascript
storyCollector.downloadMarkdown();
```

### Create a manual checkpoint

```javascript
storyCollector.checkpoint();
```

### Pause the JavaScript collector

```javascript
storyCollector.stop();
```

### Resume the JavaScript collector

```javascript
storyCollector.restart();
```

### Restore a previous JSON checkpoint

```javascript
storyCollector.restore();
```

## Automatic Checkpoints

The collector attempts to create automatic JSON checkpoints when either of the following conditions is met:

- 50 additional messages have been collected.
- 10 minutes have passed since the previous checkpoint, provided new messages have been collected.

Checkpoints help reduce the risk of losing collection progress if the browser crashes, closes, or refreshes.

Checkpoint files are saved through your browser's normal download system.

Make sure your browser permits the downloads and that the files are actually saved.

## Export Formats

### JSON

Recommended for backups and recovery.

JSON exports preserve collected message text, message identifiers, roles, and captured HTML.

### Markdown

Recommended for reading, writing, and transferring conversation content.

Markdown exports preserve supported formatting in a more readable and portable format.

## Important Limitations

Story Collector is currently an early prototype.

- Collection depends on ChatGPT's webpage structure.
- Changes to ChatGPT may temporarily break the collector.
- Messages must become available on the page before they can be captured.
- Scrolling too quickly may result in missed messages.
- Automatic end-of-conversation detection is not yet implemented.
- Switching conversations without refreshing may mix messages from different conversations.
- Restoring checkpoints may affect message ordering.
- Attachments, images, interactive elements, and other non-text content may not be preserved.
- Some complex Markdown formatting may not convert perfectly.
- Global hotkeys may conflict with other applications.
- Cross-browser compatibility has not been extensively tested.

Always verify exported conversations before relying on them as your only backup.

Refresh the browser before starting collection in a different conversation, but make sure your existing collection has been exported first.

## Privacy

Story Collector is designed to process collected conversation content locally.

The provided collector does not intentionally transmit archived conversation content to an external server.

Exports and checkpoints may contain sensitive or private information.

Do not publicly upload your personal conversation archives, checkpoints, or other sensitive exported content.

## Running From Source

Install Python and the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Launch the application:

```bash
python AutoScroller.py
```

The JavaScript collector does not require additional JavaScript packages.

## Planned Features

- Improved conversation isolation.
- Permanent message exclusions.
- Improved checkpoint restoration and message ordering.
- More reliable message collection.
- Improved export formatting.
- Automatic end-of-conversation detection.
- Integrated message previews.
- Additional export options.
- Improved browser compatibility.
- A dedicated browser extension.

The long-term goal is to combine conversation collection, scrolling, checkpoint management, and exporting into a unified browser extension.

## Feedback and Bug Reports

If you encounter a bug or have a feature suggestion, please open an issue on this repository.

When reporting a bug, include:

- Application version.
- Operating system.
- Browser.
- A description of the issue.
- Steps to reproduce the issue.
- Screenshots or error messages, if available.

Please remove any private conversation content before submitting screenshots, logs, or exported files.

## Disclaimer

Story Collector is an independent, unofficial project.

It is not affiliated with, endorsed by, or maintained by OpenAI.

This software is provided as-is. Always maintain independent backups of important conversations.

## License

This project is licensed under the MIT License.

See the LICENSE file for more information.
