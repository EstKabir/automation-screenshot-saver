# Future Features

The following ideas are candidates for future releases. They are not currently implemented and may change or be replaced as the project evolves.

## Near-term improvements

| Feature | Description | User benefit |
| --- | --- | --- |
| Capture preview | Show a preview of the most recently captured image in the capture window. | Makes it easier to confirm that the capture contains the intended content. |
| Configurable image format | Offer PNG, JPEG, and WebP output with format-specific quality settings. | Supports smaller files or workflows that prefer formats other than PNG. |
| Capture delay | Add an optional countdown before hiding the application and taking a capture. | Allows menus or temporary UI elements to appear before capture. |
| Recent captures | Add a thumbnail list or gallery for recently saved captures. | Provides quick access without opening a separate file browser. |
| Keyboard shortcuts | Add shortcuts for capture, area visibility, configuration, export, and application close. | Speeds up repeated capture sessions. |
| Save/open area presets | Save multiple named selection areas and restore them when needed. | Reduces repeated positioning and resizing for recurring tasks. |

## Capture and selection

- **Full-screen and monitor capture:** add options to capture the entire workspace or a selected monitor instead of only a manually resized area.
- **Window capture:** provide a workflow for selecting an application window, subject to operating-system and desktop-environment APIs.
- **Multiple selection areas:** capture a sequence of named areas in one operation.
- **Capture annotations:** optionally add timestamps, labels, borders, arrows, or highlights to a saved image.
- **Cursor capture:** let users choose whether to include the mouse cursor.
- **Selection guides:** display coordinates, dimensions, aspect-ratio guides, and snap-to-screen behavior.
- **Selection profiles:** combine a destination folder, suffix, delay, format, and area into a reusable profile.

## File management

- **Capture browser:** browse thumbnails from the selected destination folder.
- **Rename, delete, and open:** manage captures directly from the application.
- **Custom file naming:** support configurable name prefixes and date/time templates in addition to the numeric suffix.
- **Folder history:** offer recently used destination folders for faster switching.
- **Duplicate protection:** retain the existing never-overwrite guarantee while providing clearer conflict reporting and automatic recovery options.
- **Automatic cleanup:** allow optional retention limits or archival rules for older captures.
- **Cloud and network folder guidance:** improve validation and error reporting for mounted network storage.

## Export

- **Additional formats:** export captures as an image archive or document formats such as JPEG, PNG, PDF, and possibly PPTX.
- **PDF layout options:** support portrait and landscape pages, custom margins, page size, numbering, and image order.
- **PDF title and metadata:** add a configurable document title, author, subject, and creation date.
- **Selected captures:** let users choose a subset of captures instead of exporting every matching PNG.
- **Merged image export:** combine selected captures into a single tall or wide image.
- **Export previews:** show the page count and a preview of the PDF layout before writing the file.

## Platform and display support

- **Wayland support:** add capture backends for supported Wayland desktop environments and clearly report unsupported portal or compositor combinations.
- **Mixed display scaling:** handle screens with different device pixel ratios and map Qt coordinates to physical capture coordinates correctly.
- **Multi-monitor improvements:** support monitors with gaps, negative coordinates, per-monitor scaling, and predictable window placement.
- **Additional desktop platforms:** evaluate native builds for other Linux distributions, macOS, and Windows.
- **Flatpak and Snap packages:** investigate permissions and screen-capture APIs for sandboxed desktop packages.

Platform support should preserve the current Linux/X11 baseline unless a feature can be implemented reliably across the supported desktop environments.

## Usability and accessibility

- **Internationalization:** move visible text to translation resources and provide translations beyond the current Portuguese interface.
- **Theme support:** add light, dark, and high-contrast themes.
- **Accessibility improvements:** improve keyboard navigation, focus indicators, screen-reader labels, and tooltip behavior.
- **In-app status history:** make recent capture and export actions easier to review.
- **Onboarding:** provide a first-run guide and a sample configuration for new users.
- **Configurable overlay:** allow users to change overlay color, border width, minimum size, and handle behavior.

## Reliability and maintenance

- **Automatic updates:** provide signed update packages and a user-controlled update check.
- **Crash reporting:** add opt-in diagnostic reporting without capturing screenshots or sensitive file paths by default.
- **Recovery and backup:** restore settings and selection areas safely after partial or interrupted writes.
- **Comprehensive integration tests:** cover X11 capture, multi-monitor geometry, window restoration, file collisions, and PDF output.
- **Packaging diagnostics:** detect missing Qt/XCB libraries and unsupported display-server configurations at startup.
- **Logging controls:** add local diagnostic logging with clear privacy boundaries and a user-visible export action.

## Automation

- **Command-line interface:** capture a configured area or predefined profile from a terminal or script.
- **Scheduled capture:** run captures at intervals or through a timer.
- **Watch workflows:** trigger exports or file processing after new captures are created.
- **Plugin or hook system:** allow local tools to process captures after save or before export.

## Suggested release sequence

1. **Short-term:** keyboard shortcuts, capture preview, capture delay, monitor-aware selection, configurable export names, and PDF options.
2. **Medium-term:** image formats and quality, capture profiles, thumbnail browsing, recent folders, and improved Wayland detection.
3. **Long-term:** window capture, automation and scheduling, plugins, Wayland support, additional platforms, and sandboxed packages.
