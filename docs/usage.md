# Screenshot Saver

## Requirements

- Linux with an X11 session, Qt `xcb` platform support, and a window compositor to display the transparent overlay.
- 100% screen scaling on every monitor: the application rejects screens where Qt reports a device pixel ratio other than 1.
- To run from source or create a build: Python 3.12 or later and [uv](https://docs.astral.sh/uv/).
- System libraries required by the Qt XCB plugin. Installation varies by Linux distribution.

Wayland, including applications running under XWayland, is not supported in this version. Start an X11 session to use the application.

On Ubuntu, if Qt cannot load the `xcb` plugin because `libxcb-cursor` is missing, install the `libxcb-cursor0` package with the system package manager.

## Installation and execution

From the project root:

```bash
uv sync
uv run python main.py
```

As a shortcut, use `make run` to execute the application with `uv`.

## Build and local installation

On a Linux machine compatible with the target machine, use `make install` to synchronize dependencies, generate the executable, and install it locally.

To run these steps manually, generate the executable:

```bash
uv sync
uv run pyinstaller --clean --noconfirm screenshot-saver.spec
```

The standalone file is `dist/screenshot-saver`. It can be copied and executed outside the project without Python or uv on the target machine. The build is specific to Linux and its architecture; system libraries required for Qt/XCB, an X11 session, a compositor, and 100% scaling remain requirements. Compatibility with other distributions or system-library versions is not guaranteed.

To install the executable, icon, and application-menu entry for the current user without sudo, run this from the project root after generating the build:

```bash
bash scripts/install-local.sh
```

The installer uses `XDG_DATA_HOME`, or `~/.local/share` when it is unset. Files are placed in `screenshot-saver/`, and the launcher is placed at `applications/screenshot-saver.desktop` inside that directory. Installation can be repeated after generating a new build. The final output lists the executable, menu launcher, and icon on separate lines. Afterwards, the application can be opened from the menu or by the installed executable without access to the project. Menu updates depend on the desktop environment.

## Usage

1. Select an existing folder and click **Continue**. The previously selected folder is filled in at the next opening; if it still exists, the application opens directly in the capture screen. If the folder was removed, the configuration screen appears with a warning to choose another destination.
2. On the capture screen, drag the blue rectangle's edges to position it and drag its lower-right corner to resize it. Clicks and drags inside the rectangle pass through to the window behind it. Use the eye button next to **Take photo** to hide or show the rectangle; hiding it does not change the selected area. The most recent position and size are saved for the next run; if the area does not fit on any screen, it returns to the center of the current screen at the default size.
3. Optionally, enter a suffix for the file name and click **Take photo**, or press **Ctrl+Shift+S** while the capture screen is active and the application window has focus. Hover over the button to see the shortcut. Capture uses the selected area even when the rectangle is hidden. The latest suffix is saved for the next run. The main window remains visible; move it completely outside the selected area before capturing. The button and shortcut are disabled and the button displays **Capturing...** while the capture is in progress. The rectangle briefly disappears so it is not included in the image. The saved path appears in the bottom bar.
4. Repeat captures, open the menu at the top and select **Configuration** to choose another destination, **Export** to generate a PDF from the images in the current folder, or **Information** to view the active save folder, the count of recognized captures, the saved capture-area position and size, the current suffix, and the application version. Use **Back** to return to capture.

The rectangle must remain within the bounds of the X11 workspace. On configurations where monitors are separated by empty spaces, avoid selecting regions without a screen. The application depends on the window manager and compositor to hide and restore the rectangle correctly.

Without a suffix, images are saved as `000001.png`, `000002.png`, and so on. With the suffix `file test`, for example, the name is `000001_file test.png`. The latest suffix is restored when the application is opened again. The suffix cannot contain `/` or the null character.

The next number is calculated from the highest numeric PNG name with at least six digits in the folder, with or without a suffix. Other names are ignored; numbering can exceed six digits. Existing files are never overwritten. Capture or folder-access errors are displayed on screen.

On the **Export** screen, choose **PDF** or **ZIP** and click **Export**. PDF saves `screenshot-saver-export.pdf` in the selected folder and includes only PNG captures numbered by Screenshot Saver, in numeric order, with one capture per A4 page and the aspect ratio preserved. ZIP saves `screenshot-saver-export.zip` in the selected folder and includes all other files and nested folders in that folder, not just screenshots. Each format replaces an earlier export of the same name without changing the source files; the ZIP archive does not include itself. If the PDF has no captures to export or a read or write failure occurs, the application reports the error.

## Tests

Use `make test` to run the tests. The equivalent command is:

```bash
uv run pytest -q
```

The UI tests use the Qt offscreen platform; it is also important to verify visual behavior in an X11 session with a compositor.
