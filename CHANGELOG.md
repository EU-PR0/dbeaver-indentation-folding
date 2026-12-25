# Changelog

## 1.2.2

- Added DBeaver Community 26.2.4, 26.2.5, 26.2.5.2, 26.3.0 and 26.3.1 to the compatibility matrix.
- Extended the model range through 2.0.53.x and the SQL editor range through 1.0.193.x after checking the SQL editor and Source viewer APIs.
- Updated the build to JDK 25 and Eclipse 2026-12 for DBeaver 26.3.1. The plug-in still targets Java 21.
- Added checks for the packaged bytecode, p2 selector and DBeaver dependency ranges before publication.

## 1.2.1

- Added verified compatibility with DBeaver Community 26.2.3 (published 2026-10-18).
- Extended `org.jkiss.dbeaver.model` compatibility through 2.0.49.x.
- Extended `org.jkiss.dbeaver.ui.editors.sql` compatibility through 1.0.189.x.
- Verified that `SQLEditorAddIn`, `SQLSourceViewer`, `DBWorkbench`, and `DBPPreferenceStore` remain unchanged from DBeaver 26.2.2.
- Re-verified the plug-in APIs used from the changed `SQLEditorBase`, including `getProjectionAnnotationModel()`, `getDocument()`, editor control access, and folding preference handling.
- Verified that `org.jkiss.dbeaver.sql.editorAddIns` and `SQLEditor.Folding.enabled` remain available in DBeaver 26.2.3.
- Automatic Compatibility selector now resolves 1.2.1 as the newest compatible implementation on DBeaver 26.2.3.

## 1.2.0

- Introduced a user-facing **Automatic Compatibility** selector feature.
- The selector feature no longer embeds one exact plug-in build; it requires `eu.pro.dbeaver.indentfolding >= 1.0.0` and lets Eclipse p2 resolve the newest implementation compatible with the DBeaver bundles installed in the application.
- Kept the implementation bundle uncategorized in the release repository so normal `Install New Software` usage presents the selector instead of asking users to choose an implementation directly.
- Renamed the implementation bundle to make direct/manual installation clearly identifiable as an internal auto-selected component.
- Added `COMPATIBILITY.md` and machine-readable `compatibility.json` with the verified DBeaver/bundle matrix.
- Added CI validation for the selector feature, hidden implementation bundle, compatibility metadata, and OSGi dependency constraints.
- Updated the public p2 landing page to explain automatic compatibility resolution.
- Kept the same feature ID so existing installations can update from pre-selector releases without reinstalling the extension.

## 1.1.2

- Added verified compatibility with DBeaver Community 26.2.2 (released 2026-10-04).
- Extended `org.jkiss.dbeaver.model` compatibility through 2.0.48.x.
- Extended `org.jkiss.dbeaver.ui.editors.sql` compatibility through 1.0.188.x.
- Verified that `SQLEditorBase`, `SQLEditorAddIn`, `SQLSourceViewer`, `DBWorkbench`, and `DBPPreferenceStore` APIs used by the plug-in remain compatible in DBeaver 26.2.2.
- Verified that the `org.jkiss.dbeaver.sql.editorAddIns` extension point and `SQLEditor.Folding.enabled` preference remain available.

## 1.1.1

- Fixed explicit region boundaries so the closing `#endregion` line is never part of its own collapsed range.
- Fixed the case where `#endregion` is indented deeper than `#region`: a competing indentation fold is no longer created on the same marker line.
- Blank lines after `#endregion` are no longer swallowed when collapsing that region.
- Suppressed indentation folding anchors on explicit `#region` / `#endregion` marker lines while region folding is enabled.
- Added dependency-free CI regression checks for region boundaries, deeper-indented closing markers, nested regions, and case-insensitive markers.

## 1.1.0

- Added folding to nested database object **Source** editors, including MySQL procedures and functions.
- The Source-editor integration also works for other DBeaver object Source pages based on `SQLSourceViewer` (for example views and triggers).
- Added explicit, indentation-independent `#region ... #endregion` folding.
- Region markers are case-insensitive, may be indented, may contain a name, and may be nested.
- Added a preference to enable/disable region folding independently from indentation folding.
- Added a preference to enable/disable folding in object Source editors.
- Explicit regions take priority over indentation folds when the two ranges would cross, preventing invalid overlapping projection regions.
- Refactored the folding engine so regular SQL editors and object Source editors share the same annotation/session logic.
- Kept compatibility with DBeaver Community 26.1.5, 26.2.0, and 26.2.1.

## 1.0.2

- Added verified compatibility with DBeaver Community 26.2.1 (released 2026-09-21).
- Extended `org.jkiss.dbeaver.model` compatibility through 2.0.47.x.
- Extended `org.jkiss.dbeaver.ui.editors.sql` compatibility through 1.0.187.x.
- Verified that the SQL Editor add-in interface, projection annotation model accessor, document accessor, and built-in folding preference used by the plug-in remain compatible in DBeaver 26.2.1.
- Added an automatic release trigger based on `RELEASE_VERSION` while retaining tag-based releases.

## 1.0.1

- Added support for DBeaver Community 26.2.0 bundle versions.
- Kept compatibility with DBeaver Community 26.1.5.
- Added configurable indentation tab width.
- Added optional temporary suppression of built-in SQL-structure folding.
- Added stale-setting recovery after an abnormal shutdown.

## 1.0.0

- Initial indentation-based SQL folding implementation.
