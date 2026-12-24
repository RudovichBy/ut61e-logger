# Changelog / Changelog

All significant changes to the project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/lang/en/).

## [3.13.0] - 2026-12-24

### ✨ Added
- **Graph bar**: Pause, Auto scale, Fit all and a mode indicator; manual zoom is no longer reset every 100 ms
- **Device indicators**: model name beside the status, AUTO/MANUAL, DC/AC, MIN/MAX/PEAK and the device bargraph
- **Multimeter control** (experimental, opt-in): backlight, HOLD, REL, RANGE/AUTO, MIN/MAX, PEAK from the Menu
- **Auto range lock while linked** (opt-in): the meter switches to MANUAL once the reading settles, removing the MΩ autorange tail
- **Show settled values only** (opt-in): the row updates only on a stable plateau (5 samples, spread ≤0.5 %, constant range)
- **View menu**: dense table (Ctrl+D), display size 40/56/72/88 pt, reset layout

### 🔧 Fixed
- Manual unit edits persist to the table, `last_session.json`, CSV/XLSX export and reference comparison
- AC modes displayed DC: bit `b[13] & 8` does not discriminate current type — it is now derived from the mode name
- Mode-line jitter fixed; Record/Clear buttons no longer raise TypeError (explicit slot signatures)
- CSV write race: the driver thread only enqueues rows, the GUI thread writes and closes with a flush before stop and on exit
- Unified buffered packet parser for WCH/CP2110: resync on `AB CD`, length and checksum validation
- Min/Max are normalized to the displayed unit and reset on range/unit change
- The stability window counts measurements, not UI ticks — the discharge tail is no longer treated as a plateau
- Dropdown menu items share a single left text edge

## [3.12.0] - 2026-12-22

### ✨ Added
- **Graph control bar**: Pause, Auto scale and Fit all buttons plus a mode indicator (Auto / Manual zoom / Paused), RU/EN localization
- **Manual zoom is respected**: mouse wheel, panning and box zoom switch the graph to manual mode — the range is no longer reset; return via Auto scale or the corner A button
- **Graph pause**: freezes rendering only; data acquisition, auto-record and statistics keep running

### 🔧 Fixed
- Manual unit edits are persisted: the change reaches the table, `last_session.json`, CSV/XLSX export and reference comparison
- `update_graph()` forced `setXRange` every ~100 ms, which made the built-in pyqtgraph menu (View All / Mouse Mode / Manual) useless while receiving data
- Clear button: the slot wrapper used `(self, *a, **kw)`, so PyQt passed the `clicked(bool)` argument and the call raised TypeError; the signature is now explicit

## [3.11.0] - 2026-12-19

### ✨ Added
- **Reference table comparison**: import a reference CSV/XLSX (same format as the app export) with a matching preview
- Combined matching key: point name (comment) → row number → position; duplicate names are disambiguated by number
- Per-row tolerances: absolute (`0.05`), percent (`5%`), range (`0.55..0.75`) plus a global default tolerance
- Statuses: OK / WARN (near limit) / FAIL / UNIT (unit mismatch) / N/A (no pair, orange highlight) / AMBIG
- Row highlighting and tooltips with **separate verdicts for units and for readings** — it is clear what exactly differs
- Summary bar above the table, a "stale" flag when data changes, Recalculate / Reset buttons
- Report export to CSV/XLSX: colored statuses, a Summary sheet listing reference points that were not measured
- Menu items: compare / recalculate / reset / export report (RU/EN)
- **Unit dropdown** in the Unit column: Ω, kΩ, MΩ, V, mV, μV, A, mA, μA, nA, Hz, kHz, MHz, F, μF, nF, pF, °C, °F, %, dB, dBm, H, mH, μH (editable list)

### 🔧 Fixed
- Manual unit edits are persisted: the change reaches the table, `last_session.json`, CSV/XLSX export and reference comparison
- Manually entered readings are shown in regular font — italics for manual values removed
- Units are no longer overwritten from the latest measurement when a reading is edited manually
- Unit-aware comparison: the `Ω` symbol is no longer stripped during normalization — a unit mismatch now yields UNIT instead of a false numeric comparison (`1.1 MΩ` vs `1.13 Ω`)
- Manually entered values are compared as numbers; recursion and freezing during manual cell editing are resolved
- Reference import dialog: columns aligned, a Unit column added, full RU/EN localization
- Comparison tooltips are translated when the interface language changes

## [3.10.0] - 2026-12-17

### ✨ Added
- **Windows 11 style interface**: Segoe UI Variable font, system accent color, rounded cards and menus, rounded window corners (DWM)
- **"Menu" button in the top-right corner** with an icon: language switch, tooltips toggle, About — these controls were removed from the toolbar
- The language item shows the **target language**: "Сменить язык → English" / "Switch language → Русский"
- Tooltip state is shown as ☑/☐ to the right of the label; all menu items are left-aligned
- **Graph / Table tabs** styled as pills: the selected one uses a blue background with white text, 12pt font

### 🔧 Fixed
- Graph / Table tab labels are fully visible, no clipping
- About dialog: equal-width tabs with full labels, padding added to the description block, text readable in dark theme
- Disconnect, Clear, Clear table and Delete selected buttons now have visible borders
- Uniform height and padding for toolbar and table-panel buttons

## [3.9.0] - 2026-12-16

### ✨ Added
- **Table persistence between runs**: JSON session `last_session.json` stored next to the EXE (portable mode)
- **Autosave** every 3 seconds when data changes, plus a forced save on window close
- **Atomic write** (temp file → replace) — the session file cannot be corrupted by a crash mid-save
- **Restore on request**: startup prompt "Saved table found: N records. Restore it?" (RU/EN)
- All record fields are stored, including mode and the manual-edit flag → diode colors and italics are restored
- "Clear table" silently removes the saved session

### 🔧 Fixed
- **EXE build**: fixed "Importing the numpy C-extensions failed" on some PCs — UPX compression disabled, numpy fully collected (`collect_all`), hidden imports added for numpy 1.x and 2.x

## [3.8.0] - 2026-12-16

### ✨ Added
- **Manual reading editing**: double-click the Value cell → enter a number or `OL`, with validation (invalid input is discarded)
- A manually edited value is shown in italics, extends the Min/Max range and recalculates the diode-mode color
- **Live link to the selected row (opt-in)**: "Update selected row" checkbox or context menu "Link measurements to row"
- The linked row updates in real time (value, Min/Max, unit, color) **without creating new records**; row highlight and "Linked to row N" status
- Overload (`OL`) no longer overwrites the last measured value; the measured value is persisted and included in exports
- Context menu "Clear manual lock" resumes live updates for the row
- **Tooltip** for the link checkbox (shown only when tooltips are enabled), translated RU/EN
- **Table font**: size 6–28 and bold, stored in QSettings, translated RU/EN

### 🔧 Fixed
- Diode-mode value color is derived from the **current** measurement mode (including editing an `OL` record into a forward voltage)
- The manual lock is no longer set spuriously during programmatic table updates
- The link survives table rebuilds, selection changes and measurement stop

## [3.7.0] - 2026-12-14

### ✨ Added
- **Table comments**: dropdown of frequent entries — editable combo box with autocomplete (double-click a cell)
- Comment cell context menu: "Frequent entries", "Add <text> to list", "Apply to selected rows", "Manage list…"
- List management dialog: add, rename, delete entries
- Starter set of 40 entries (RU/EN); one shared list for all measurement modes
- List stored in QSettings (`comment_presets_json`); user entries persist between runs
- Presets are shown in the current UI language (RU/EN); technical names (VCC_CORE, GND…) are identical in both languages

## [3.6.0] - 2026-12-14

### ✨ Added
- **Diode test mode (DIDOE)**: color indication of the reading by voltage range:
  - Short circuit (below diode SC threshold) — red
  - ~0.2–0.4 V — orange (Schottky / germanium)
  - ~0.5–0.8 V — green (silicon)
  - ≥0.9 V — blue (LED / high forward voltage)
- Color is applied to the main display, floating window, table row and row font in XLSX export
- The Comment column keeps a neutral color (in the table and in XLSX)
- **Dark native Windows title bar**: the caption follows the app theme (main window, floating window, About dialog); Windows 10 1809+ / Windows 11, graceful fallback on older systems

## [3.5.1] - 2026-12-07

### 🔧 Fixed
- **Table export**: CSV and XLSX files now respect column visibility checkboxes
- Min, Max, and Comment columns are included in export only if corresponding checkboxes are enabled
- Fixed `export_table_csv()` and `export_table_xlsx()` methods

All significant changes to the project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/lang/en/).

## [3.5.0] - 2026-12-07

### 🎯 Stable Release

Final version with a full feature set and all fixes included.

### ✨ Key Features
- **Floating window** displaying multimeter readings, overlaying other applications
- **Dark/light theme toggle** for the entire application
- **"About" window** featuring tabs and a guide sourced from `CHANGELOG.md`
- **Real-time graphing** (~3 Hz)
- **Data logging table** with automatic entry creation upon probe contact
- **Noise detector** for signal filtering during voltage measurements
- **Short-circuit highlighting** (in red) during continuity and diode testing
- **Tooltips** for all interface elements
- **Automatic settings save**
- **Bilingual interface** (Russian/English)
- **Data export** in CSV and XLSX (Excel) formats

### 🔧 Fixes
- Fixed record deletion in the data table (now deletes selected rows)
- Resolved an issue where comments were lost when deleting a record
- Fixed the rendering of checkbox icons and spin-box arrows
- Fixed translation issues in the "About" window when changing the language
- Fixed an issue where the floating window would not close when the main application was closed
- **Improved tooltip management at startup** — tooltips are now correctly disabled by default

## [3.4.0] - 2026-12-07

### 🎯 First Stable Release

The first release with a full set of features for professional use of the UNI-T UT61E+ multimeter.

### ✨ Added
- **Floating window** with multimeter readings on top of other programs
- **Dark/light theme switcher** for the entire program
- **About window** with tabs and version history from CHANGELOG.md
- **"Check for updates" button** in the "About" window
- **"Support the project" button** (link to GitHub)
- **"Open settings folder" button**
- **Translation of the "About" window** when switching languages ​​RU/EN
- **Version history filtering** — only major and minor versions (X.Y.0)
- **Preparation for publishing on GitHub** — all .md files updated
- **Preparation for EXE build** — spec file and build.py updated

### 🔧 Fixed
- All Bugs accumulated in versions 3.0.0 - 3.3.19
- Fixed display of checkbox icons and spinbox arrows
- Fixed closing of a floating window along with the program
## [3.3.19] - 2026-12-06

### 🔧 Fixed
- **Checkboxes and Spinboxes**: Fixed an issue where checkboxes and arrows were not displayed or merged with the background
- **Root of the problem**: The global rule `QWidget { background-color: ... }` in QSS broke the native rendering of child widgets (checkbox indicators, spinbox buttons)
- **Solution**: Switch to `QPalette` (Qt's native color-changing mechanism) + `Fusion` style (fully supports palettes)
- QSS is reserved for specific elements only: QGroupBox, QTabWidget, QTableWidget, QScrollBar, QMenu, QToolTip
- Checkboxes, radio buttons, spinboxes, and QLineEdit are now drawn natively by Qt, taking the palette into account.
- Floating windows have also been migrated to QPalette.
## [3.3.18] - 2026-12-06

### 🔧 Fixed
- **Final solution to the icon issue**: completely removed customization of `QCheckBox::indicator` and `QSpinBox::up-button/down-button`
- Added setting for the native Windows style (`windowsvista`) in `main.py`
- Qt now uses standard Windows elements, which are guaranteed to work in both themes.
- This is a compromise: elements look like standard Windows elements, but functionality is guaranteed.
## [3.3.17] - 2026-12-06

### 🔧 Fixed
- **Checkbox Borders**: Added visible borders (`border: 1px solid #888888`) for ::indicator in both themes
- **Spinbox Arrows**: Added custom ::up-button and ::down-button with visible borders and background; native Qt arrows are displayed automatically
- **Radio Buttons**: Added visible borders for ::indicator
- The fix works in both themes (dark and light)
## [3.3.16] - 2026-12-06

### 🔧 Fixed
- **Checkbox Icons**: Removed `QCheckBox::indicator` customization — Qt now draws standard Windows checkboxes with check marks
- **Arrows Spinboxes**: Removed customization of `QSpinBox::up-button/down-button` — Qt now draws standard Windows arrows ▲▼
- This is a compromise: the elements look like standard Windows ones, but are guaranteed to work.
## [3.3.15] - 2026-12-06

### 🔧 Fixed
- **Checkbox and Radio Button Icons**: Removed broken SVG data-URIs, now Qt draws native checkmarks and dots over a blue background.
- **Spinbox Arrows**: Removed custom border triangles, now Qt draws native arrows ▲▼
- The fix works in both themes (dark and light).
## [3.3.14] - 2026-12-06

### 🔧 Fixed
- **Checkbox display in light theme**: Fixed an issue where checkboxes were displayed as empty squares without checkmarks.
- **Spinbox button display**: Added styles for the increase/decrease buttons (up/down arrows) in QSpinBox and QDoubleSpinBox.
- Improved visibility of controls in light theme.
## [3.3.13] - 2026-12-06

### 🏗️ Added
- **Preparing for EXE file build**:
- Created spec file `ut61e_logger.spec` with correct settings.
- Created convenient build script `build.py`.
- Updated `BUILD_EXE.md` with up-to-date instructions.
- Updated `.gitignore` to exclude build artifacts.
- Included in the build: `icon.ico`, `CHANGELOG.md`. `CHANGELOG_EN.md`, `LICENSE`, `README.md`
- All necessary hidden imports have been added (hid, openpyxl, pyqtgraph, numpy, PyQt5)

## [3.3.12] - 2026-12-06

### 🔧 Fixed
- **Error `AttributeError: 'AboutDialog' object has no attribute 'main_window'`**: Fixed an issue where the `_build_changelog_html()` method was called before the `self.main_window` attribute was initialized.
- The `self.main_window = parent` attribute is now guaranteed to be assigned at the very beginning of `__init__`.
- Added safe access via `getattr(self, 'main_window', None)`.
## [3.3.10] - 2026-12-06

### 🔧 Fixed
- **Unicode escape error**: Fixed an issue where Python interpreted `\U` in the registry path. `HKEY_CURRENT_USER\UT61E\UT61E_Logger` as the beginning of a Unicode escape sequence
- All backslashes in the registry path are now correctly escaped.
## [3.3.8] - 2026-12-06

### ✨ Improved
- **Version history in the 'About' window**: now only major and minor versions (X.Y.0) are displayed, without patches (X.Y.Z where Z > 0)
- For example: 3.3.0, 3.2.0, 3.1.0, 3.0.0, 2.3.0, 2.2.0, 2.1.0, 2.0.0, 1.2.0, 1.1.0, 1.0.0
- Patches (3.3.1, 3.3.2, etc.) are not displayed, but are taken into account in the current version. Programs
## [3.3.7] - 2026-12-06

### 🔧 Fixed
- **`NameError: name 're' is not defined`**: Added import of the `re` module to the top of the `main_window.py` file
- Added local import of `re` to the `_build_changelog_html()` method for reliability
- The 'About' window now correctly displays the version history
## [3.3.6] - 2026-12-06

### 🔧 Fixed
- **Syntax errors in the _build_changelog_html() method**: Complete rewrite of the method using string concatenation instead of f-strings to avoid quote conflicts
- The method now correctly parses CHANGELOG.md and displays the version history in the 'About' window
## [3.3.5] - 2026-12-06

### 🔧 Fixed
- **Syntax error in regular expression**: Fixed an issue where the regex string for parsing CHANGELOG.md used a single quote without closing it.
- Now uses a double quote to correctly evaluate the regular expression.
## [3.3.4] - 2026-12-06

### 🔧 Fixed
- **Floating Window Theme**: Fixed an issue where the floating window content remained light in the dark theme. All widgets (value, mode, Min/Max, buttons) now change color correctly when switching themes.
- **About the program**: The version history is now loaded directly from the CHANGELOG.md file, automatically displaying the last 15 versions with a full description of the changes.
- Added a program description to the top of the 'Version History' tab.
## [3.3.3] - 2026-12-06

### 🔧 Fixed
- **Chart remains light in light theme**: guaranteed replacement of all chart colors to dark ones (`#2b2b2b` background, `#e0e0e0` text/axes) regardless of the selected application theme.
- **Theme button translation**: The ☀️/🌙 button is now correctly translated when switching languages ​​(RU/EN), not just when clicked.
- Added a theme button text update to the method. `retranslate_ui()`
## [3.3.2] - 2026-12-06

### 🔧 Fixed
- **Graph always dark**: In the light theme, the pyqtgraph graph now remains dark for better data readability.
- **Icons in the floating window**: Fixed the display of the pin (📌), minimize (─), and close (✕) buttons — explicit styles with a contrasting text color have been added.
- Floating window control buttons are now displayed correctly in both themes.
## [3.3.1] - 2026-12-06

### 🔧 Fixed
- **`UnboundLocalError: cannot access local variable 'settings'`**: Fixed an issue where the theme loading line in `load_settings()` was using the `settings` variable before it was Initialization
- Now uses a direct call to `QSettings('UT61E', 'UT61E_Logger').value(...)` without depending on a local variable.
## [3.3.0] - 2026-12-06

### ✨ Added
- **Dark/light theme switch** for the entire program
- **☀️/🌙** button in the top bar for quick theme switching
- **Global QSS styles** for all widgets:
- Main window, dialogs, tabs
- Record table (with alternating rows)
- Pyqtgraph graphs (background, axis, and text color)
- Buttons, input fields, checkboxes
- Menus, tooltips, and status bar
- **Saving theme choice** in QSettings — restored on next launch
- **Theme synchronization** with floating Window
- Localization of the theme button in two languages ​​(RU/EN)

## [3.2.3] - 2026-12-06

### 🔧 Fixed
- **Floating window closes with the program**: When the main window closes, the floating window now also closes, rather than remaining running in the background.
- Added the `force_close()` method to `FloatingWindow` for full closing (bypassing `event.ignore()`).
- Added explicit closing of the floating window while saving its settings to the `closeEvent` of the main window.
- Stop the floating window update timer when closing.
## [3.2.2] - 2026-12-06

### 🔧 Fixed
- **`AttributeError: 'WCHDriver' object has no attribute 'is_connected'`**: Added secure connection state detection for any driver.
- **Values ​​in the floating window**: now read directly from the main ones. Signatures + custom 200ms timer, update no longer depends on calls from MainWindow
- **Dock 📌**: Fixed the `WindowStaysOnTopHint` flag disappearing/not being applied — use `setWindowFlag()` while maintaining visibility and `raise_()`
- **Minimized Mode**: The value is now visible in a narrow strip (previously hidden along with the content)
- **Double-click copy** restored
## [3.2.1] - 2026-12-06

### 🔧 Fixed
- **`NameError: name 'QFrame' is not defined`**: Added import of `QFrame` from `PyQt5.QtWidgets`
- Floating windows now open correctly without errors
## [3.2.0] - 2026-12-06

### ✨ Added
- **Floating window with multimeter readings**: a compact window displayed on top of other windows
- **Large value** centered for easy reading
- **Min/Max statistics** at the bottom of the window
- **Always on top mode** with a pin button 📌
- **Minimize to a narrow strip** - only the value remains
- **Adjustable transparency** (50%, 75%, 90%, 100%) via the context menu
- **Light/Dark theme** - switch via the context menu
- **Double-click copy** - copy to clipboard
- **Color status indicator**:
- 🟢 Green indicator - normal value
- 🔴 Red text - short circuit (SC)
- 🟡 Yellow text — open circuit (OL)
- 🔴 Red indicator — no connection
- **Drag a window with the mouse** by any part
- **Save window settings**: position, size, opacity, theme, docked state
- **'📌 Floating Window'** button in the top bar next to 'About'
## [3.1.3] - 2026-12-06

### 🔧 Fixed
- **'SyntaxError: unterminated string literal' error in `i18n.py`**: Fixed an issue where multi-line values ​​of the `changelog_*_items` keys were inserted as regular strings with real line breaks
- All keys now use escaped `\n` within single quotes
## [3.1.1] - 2026-12-06

### 🔧 Fixed
- **`NameError: name 'QIcon' is not defined`**: Added `QIcon` import from `PyQt5.QtGui`
- **`QTabWidget` duplication**: Removed class duplication in `PyQt5.QtWidgets` import
- The "About" dialog now opens correctly
## [3.1.0] - 2026-12-06

### ✨ Added
- **`About' dialog**: A compact tabbed dialog opened by the button next to the language switcher
- **`General' tab**: Version, author (Oleg Rudovich), program purpose, license, GitHub link
- **`Version History' tab**: Scrollable list of key changes
- **``Technologies and References'' tab**: List of technologies supported Hardware
- **Action buttons**: 'Check for updates' (opens Releases), 'Support' (opens GitHub), 'Open settings folder'
## [3.0.0] - 2026-12-06

# 🎯 Transition to a new major version

The beginning of a new era for the UNI-T UT61E+ Data Logger project. Includes all the features accumulated in versions 2.x and lays the foundation for further development.

### 📋 New Versioning Rules (Semantic Versioning)

Starting with version 3.0.0, the project uses semantic versioning:

| Change Type | Example | When Applicable |
|---------------|---------|-------------------|
| 🐛 **Patch / Bug Fix** | 3.0.0 → 3.0.1 → 3.0.2 | Bug fixes, minor tweaks |
| ✨ **New Features** | 3.0.0 → 3.1.0 → 3.2.0 | Adding New Features |
| 🎯 **Major Release** | 3.0.0 → 4.0.0 | Major Changes, Breaking Changes |

### ✨ All features included in V3.0.0

#### 🔌 Hardware Support
- Two USB adapters: WCH CH9329 and Silicon Labs CP2110
- Automatic adapter type detection
- Connection type displayed in status

#### 📈 Data Visualization
- Real-time graph (~3 Hz)
- Min/Max display on graph
- Dark theme
- Automatic axis scaling
- Instant reset when changing multimeter mode

#### 📋 Record Table
- Auto-record when touching with probe (disabled by default)
- Manual recording of current reading
- Recording of OL values ​​(open circuit)
- Editable comments
- Configurable column visibility (Min/Max/Comment)
- Red highlighting of short-circuited records

#### 🔊 Smart Filters
- Voltage-only noise detector (V, mV)
- Adjustable noise threshold (0.001 - 1.0 V)
- Significant value change detector (10%)
- DIDOE and CONT noise detector exclusion

#### 🔴 Short-circuit visual highlighting
- Red bold font for short circuits on the display
- Red bold font for short circuits in the table
- Adjustable short-circuit threshold for continuity (0.1 - 100 Ohms)
- Adjustable diode short-circuit threshold (0.01 - 1.0 V)

#### 💡 Interface
- Bilingual interface (RU/EN) with a toggle button
- Tooltips for 14+ elements
- Tooltips for labels and widgets
- Tooltip toggle (on/off)
- Application icon (icon.ico)
- Version in header Windows

#### 💾 Saving Settings
- Automatically Save on Close
- Automatically Restore on Startup
- Saving Window Size and Position
- Saving Last Export Directory
- Storing in Windows Registry / Linux Config / macOS Plist

#### 📤 Data Export
- CSV with ';' Separator
- XLSX (Excel) with Formatting and Colored Headers

#### 📚 Documentation
- Complete User Guide (docs/USAGE.md)
- Installation Instructions (INSTALL.md)
- Building an EXE File (BUILD_EXE.md)
- Troubleshooting (TROUBLESHOOTING.md)
- Contributing Guide (CONTRIBUTING.md)
- Change Log (CHANGELOG.md)

#### 🗂️ Project Organization
- The `patch/` folder for patch scripts (ignored by Git)
- `bak/` folder for backups (ignored by Git)
- `patch_base.py` base module for all patches
- `check_docs.py` documentation check script
- `create_docs.py` GitHub preparation script
## [2.3.18] - 2026-12-04

### 🔧 Fixed
- **Language switching (complete method rewrite)**: Fixed an issue where the RU/EN button did not switch the interface language.
- **Root of the problem**: the `self.current_language` switching logic was missing in the language switching method. The method called `retranslate_ui()` but didn't change the language.
- **Solution**: Completely rewrite the language change method with the correct implementation:
- Switch `self.current_language` between 'ru' and 'en'
- Call `self.i18n.set_language()` to update the i18n object
- Call `self.retranslate_ui()` to translate the interface
- Added i18n synchronization to the beginning of `retranslate_ui()` as an additional safeguard.

### 🔍 Diagnostics
Now, when you click the RU/EN button, the console shows:
```
[DEBUG] Language switched to: en
[DEBUG] Language switched to: ru
[DEBUG] Language is saved: en
```
Fixed
- **Language Switching (Reliable Version)**: Fixed an issue where the RU/EN button did not switch the interface language.
- **Root of the Problem**: The language change method updated the `self.current_language` field, but did NOT call `self.i18n.set_language()`. Because of this, the `i18n` object remained in its old state, and `self.i18n.tr()` returned text in the old language.
- **Solution**: A forced synchronization of `self.i18n.set_language(self.current_language)` was added to the beginning of the `retranslate_ui()` method. Now, `i18n` is always in the correct state before translating the interface.
- Additional: A call to `self.i18n.set_language()` was added to the language change method for explicit switching.

### 🔍 Diagnostics
Now, when you click the RU/EN button, the console displays:
```
[DEBUG] Language change triggered. Current: ru
[DEBUG] Language change triggered. Current: en
[DEBUG] Saved language: en
```
## [2.3.16] - 2026-12-04

### 🔧 Fixed
- **Language Saving (Reliable Version)**: Fixed an issue where language settings were not saved when closing the program.
- Added multiple search strategies for the language change method (by name, via button, via set_language).
- Added synchronization of `self.current_language` in the language change method immediately after calling `self.i18n.set_language()`.
- Added synchronization of `self.current_language` in `load_settings()` when loading a language.
- Added debugging to `save_settings()` for diagnostics: the console will show which language is being saved.
- Checked initialization of `self.current_language` in `__init__`.

### 🔍 Diagnostics
When closing the program in The console will show:
```
[DEBUG] Language change triggered. Current: ...
[DEBUG] Saved language: ...
```
## [2.3.14] - 2026-12-04

### 🔧 Fixed
- **Saving table columns**: Fixed an issue where column visibility settings (Min/Max/Comment) were not saved between program launches.
- **Updating labels when changing languages**: Now, when switching languages ​​(RU/EN), the following are updated correctly:
- Connection status ("Connected"/"Disconnected")
- Mode and units of measurement
- Current value
- Added localization keys for top panel labels.

## [2.3.13] - 2026-12-04

### 🔧 Fixed
- **Error `AttributeError: 'I18N' object has no attribute 'current_language'`**: Added The `self.current_language` field in the `MainWindow` class is synchronized with `i18n`
- Added the `self.last_export_dir` field to store the last export directory
- Fixed the `load_settings()` and `save_settings()` methods to work correctly

## [2.3.12] - 2026-12-04

### ✨ Added
- **Saving program settings**: all settings are now automatically saved upon closing and restored upon next launch
- Uses the **QSettings** mechanism (built into Qt)
- On Windows, settings are stored in the registry (`HKEY_CURRENT_USER\Software\UT61E\UT61E_Logger`)
- On Linux — in `~/.config/UT61E/UT61E_Logger.conf`
- On macOS — in `~/Library/Preferences/com.UT61E.UT61E_Logger.plist`

### 📋 Saved settings
- Interface language (RU/EN)
- Hint switch state
- Auto-record on probe touch (on/off)
- Auto-record OL (on/off)
- Stabilization delay
- OL duration
- Noise threshold
- Continuity short-circuit threshold
- Diode short-circuit threshold
- Table column visibility (Min/Max/Comment)
- Last export directory
- Window size and position

## [2.3.11] - 2026-12-04

### 🔧 Changed
- **Hints are disabled by default**: the "💡 Hints" checkbox is now unchecked by default; the user must explicitly enable hints.
- This improves the first launch of the program—the interface is not Overloaded with pop-ups

### ✨ Added
- **Application Icon**: Added the 'icon.ico' file, which appears:
- In the program window title
- On the Windows taskbar
- In the list of running applications
- In the EXE file when building with PyInstaller
- The icon is automatically loaded from the 'icon.ico' file in the project root

## [2.3.10] - 2026-12-04

### ✨ Added
- **Tooltip Toggle**: Added a "💡Tooltip" checkbox next to the language switch button (RU/EN)
- Allows you to enable or disable tooltips for all interface elements
- When disabled, all tooltips are cleared immediately
- When enabled, tooltips are restored
- Localized in two languages ​​(Russian/English)
- Has its own tooltip

## [2.3.9] - 2026-12-04

### ✨ Added
- **Header Tooltips**: Tooltips are now displayed not only when hovering over values ​​(spinboxes), but also when hovering over setting item titles (labels).
- Affected items:
- Stabilization Delay
- OL Duration
- Noise Threshold
- Continuity Short Threshold
- Diode Short Threshold

### 🔧 Fixed
- **Label Spells**: Fixed an issue with incorrect text encoding in the "Noise Threshold," "Continuity Short Threshold," and "Diode Short Threshold" labels.
- All labels now use `i18n.tr()` and are correctly translated when changing languages.

## [2.3.8] - 2026-12-04

### 🔧 Fixed
- **Tooltips**: A radical solution - tooltips are now set **directly upon creation** of each widget in `init_ui()`, rather than through a separate method.
- This ensures that tooltips are set at the correct time in the widget's lifecycle (before adding to the layout).
- Fixed an issue where tooltips only worked for checkboxes.

## [2.3.7] - 2026-12-04

### 🔧 Fixed
- **Error `AttributeError: type object 'Qt' has no attribute 'WA_ShowToolTip'`**: Removed the non-existent attribute Qt.WA_ShowToolTip.
- **Tooltips**: Added the `showEvent()` method, which calls `setup_tooltips()` 200 ms after the window is shown.
- This Ensures that tooltips are set when all widgets are already displayed on the screen.

## [2.3.6] - 2026-12-04

### 🔧 Fixed
- **Tooltips**: Added forced activation of tooltips via `setAttribute(Qt.WA_Hover, True)` and `setAttribute(Qt.WA_ShowToolTip, True)`
- This solves the issue where Qt did not display tooltips for some widget types (QDoubleSpinBox, QPushButton) inside containers.
- After setting the tooltip, `widget.update()` is called to force a display update.

## [2.3.5] - 2026-12-04

### 🔧 Fixed
- **Tooltips**: Fixed an issue where tooltips were only displayed for 2 items out of 14
- **Root Cause**: The `setup_tooltips()` method was called before window initialization was complete.
- **Solution**: `setup_tooltips()` is now called via `QTimer.singleShot(100, ...)` — after all widgets have been fully initialized.
- Added debugging to `setup_tooltips()` for diagnosing issues.
- Added error handling via `try/except` — if one widget fails to update, the others will continue to work.

## [2.3.4] - 2026-12-04

### 🔧 Fixed
- **Tooltips**: Tooltips functionality has been completely fixed — tooltips are now displayed for all settings elements and control buttons.
- Created a separate `setup_tooltips()` method for centralized tooltip setup.
- Tooltips are now updated correctly when changing languages.

### ✨ Added
- Tooltips For table control buttons:
- Write Current
- Write OL
- Delete Selected
- Clear Table
- Export CSV
- Export XLSX

## [2.3.3] - 2026-12-04

### ✨ Added
- **Tooltips** in the Auto-Record settings section: hovering the mouse over settings items displays a brief description of their function.
- Tooltips are available in two languages ​​(Russian and English).
- Tooltips have been added for the following items:
- ☑ Auto-Record on Probe Touch
- Stabilization Delay
- ☑ Auto-Record OL
- OL Duration
- Noise Threshold
- Continuity Threshold
- Diode Short-Circuit Threshold
- Status Indicator

## [2.3.2] - 2026-12-04

### 🔧 Fixed
- **Tab Names**: Short tab names have been forced to be used for the "📈 Graph" and "📋 Table" tabs — the text now fits completely within any window width.
- **Tab font size**: decreased from 12px to 11px for better display.
- **Tab margins**: decreased from 8px 15px to 6px 12px.

## [2.3.1] - 2026-12-04

### ✨ Added
- **Visual short circuit highlighting**: In the continuity (CONT) and diode (DIDOE) modes, short circuit values ​​are now highlighted in red.
- **Adjustable short circuit thresholds**: The user can configure short circuit thresholds for each mode:
- Continuity short circuit threshold (default 1.0 Ohm)
- Diode short circuit threshold (default 0.1 V)
- **Highlighting in large display**: The short circuit value is displayed in red. Bold
- **Highlighting in the table of records**: Rows with short circuits are highlighted in red and bold

### 🔧 Fixed
- **Short circuit recording in DIDOE mode**: short circuits are now correctly recorded in diode test mode
- **CONT and DIDOE modes excluded from the noise detector**: small values ​​in these modes are now correctly processed

## [2.3.0] - 2026-12-04

### ✨ Added
- **Voltage-only noise detector**: the noise filter now only works when measuring voltage (V, mV), and is not applied to other modes (Ohms, current, frequency, etc.)
- **Adjustable noise threshold**: the user can adjust the noise threshold in the UI (spinbox "Noise threshold", range 0.001 - 1.0)
- **Smart handling of probe removal**: If noise appears after a real voltage measurement, the program correctly resets the segment (as with OL)

### 🔧 Fixed
- **False recordings when removing the probes**: In DC mode, when removing the probes, the multimeter showed noise (~0.003V), which was mistakenly recorded as a new measurement.
- **Applying the noise detector to all modes**: Previously, the filter was applied to all units of measurement, which could lead to missing real small values ​​in Ohms/Hz/Current modes.

## [2.2.0] - 2026-12-04

### 🔧 Fixed
- **Mode Switching Delay**: When changing the multimeter mode (DCV/ACV/Ohm, etc.), the statistics and graph are now reset immediately, rather than displaying old data.
- **Statistics Time Reset**: After stopping recording, the timer in the statistics line is now reset correctly.
- **Tab Display**: Shortened the names of the "Graph" and "Table" tabs so that the full text fits at any window width.

### ✨ Improved
- **Version in Title**: The current program version (v2.2.0) is now displayed in the window title.
- **Auto-Recording Disabled by Default**: The user must explicitly enable auto-recording—this prevents accidental data recording on first launch.
- Reduced the tab font size for better display.

## [2.1.0] - 2026-12-03

### ✨ Added
- **Support for two types of USB adapters**: WCH CH9329 and Silicon Labs CP2110
- **Automatic detection** of the connected adapter type
- **Display of the connection type** in the status bar (WCH HID / CP2110)
- **"⚡ Record OL"** button for manually recording an open circuit
- **Automatic recording of OL** during a long open circuit (configurable duration 0.5-10 sec)
- **PDF documentation** with a detailed description of all functions

### 🔧 Improved
- Fixed a unit display error (Ω, °C, kΩ, etc. are now displayed correctly)
- Min/Max are now calculated **only for the current touch**, not for the entire session
- Comments are not lost when adding new entries
- Auto-recording is now performed in GUI stream (crashes eliminated)

## [2.0.0] - 2026-12-02

### ✨ Added
- **"Graph" tab** with real-time visualization
- **"Records table" tab** with customizable columns
- **Auto-record on touch with probe** (OL → value transition detector)
- **Customizable stabilization delay** (0.1 - 5.0 sec)
- **Auto-record status indicator** (Waiting / Stabilizing / Recorded)
- **Export table to CSV** with `;` separator
- **Export table to XLSX** (Excel) with formatting
- **Column visibility checkboxes** (Min, Max, Comment)
- **Editable comments** in the table
- **Bilingual interface** (RU/EN) with toggle button

### 🏗️ Changed
- Completely redesigned interface using `QTabWidget`
- Switch to PyQt5 (instead of PyQt6) for stability
- Improved driver architecture (base class + specializations)

## [1.2.0] - 2026-12-01

### ✨ Added
- Support for WCH CH9329 adapter (VID 0x1A86, PID 0xE429)
- Correct handling of HID packets with a length byte
- Packet checksum verification

### 🔧 Improved
- Improved connection error handling
- Added detailed error messages

## [1.1.0] - 2026-11-30

### ✨ Added
- Basic real-time graph visualization
- Measurement statistics (Min, Max, Average, Points, Time)
- Data logging to CSV
- Data export

### 🐛 Fixed
- Fixed the `'Measurement' object has no attribute 'display_decimal'` error
- Fixed the `list index out of range` error when parsing packets

## [1.0.0] - 2026-11-29

### ✨ First release
- Basic connection to the UNI-T UT61E+ multimeter via CP2110
- Display of the current reading
- Simulation mode for testing
- Basic graphical interface