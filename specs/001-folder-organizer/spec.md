# Feature Specification: Folder Organizer

**Feature Branch**: `001-folder-organizer`
**Created**: 2026-05-08
**Status**: Draft
**Input**: User description: "i want to create an app to clean up a folder taking the input from the user with folder path. I want the files to be categorized into sub folders"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Organize Files by Category (Priority: P1)

A user has a messy folder (e.g., Downloads) filled with mixed files. They run the app, provide the folder path, and the app automatically moves files into organized subfolders based on file type — for example, Images, Documents, Videos, Audio, Archives, Code, and Others.

**Why this priority**: This is the core value of the app — transforming a disorganized folder into a neatly categorized structure. Without this, the app delivers no value.

**Independent Test**: Can be fully tested by pointing the app at a folder with mixed file types and verifying all files are moved into appropriate subfolders.

**Acceptance Scenarios**:

1. **Given** a folder containing mixed files, **When** the user provides the folder path and confirms, **Then** all files are moved into appropriate subfolders grouped by type.
2. **Given** a folder with image files (jpg, png, gif, svg), **When** the app processes the folder, **Then** all image files are moved into an "Images" subfolder.
3. **Given** a folder with document files (pdf, docx, txt), **When** the app processes the folder, **Then** all document files are moved into a "Documents" subfolder.
4. **Given** a folder with files of unknown or no extension, **When** the app processes the folder, **Then** those files are moved into an "Others" subfolder.

---

### User Story 2 - Preview Before Organizing (Priority: P2)

Before committing any changes, the user wants to see a preview of what will happen — which files will go where — without actually moving anything.

**Why this priority**: Prevents accidental data loss and builds user trust, especially when working with important files.

**Independent Test**: Can be fully tested by running the app in preview mode and verifying that no files are actually moved while a complete plan is displayed.

**Acceptance Scenarios**:

1. **Given** a valid folder path is provided, **When** the user chooses preview mode, **Then** the app displays every file alongside its proposed destination subfolder without moving any files.
2. **Given** a preview is shown, **When** the user confirms they want to proceed, **Then** the app performs the actual file moves as described in the preview.
3. **Given** a preview is shown, **When** the user cancels, **Then** no files are moved and the folder remains unchanged.

---

### User Story 3 - Handle Filename Conflicts Safely (Priority: P3)

When organizing, a file with the same name already exists in the destination subfolder. The app handles this gracefully without overwriting existing files.

**Why this priority**: Prevents silent data loss; users must be able to trust the app never destroys their files.

**Independent Test**: Can be tested by placing two files with the same name such that they would be moved to the same subfolder.

**Acceptance Scenarios**:

1. **Given** a file "report.pdf" already exists in the "Documents" subfolder, **When** another "report.pdf" is to be moved there, **Then** the incoming file is renamed (e.g., "report (1).pdf") rather than overwriting the existing one.
2. **Given** a naming conflict is resolved by renaming, **When** the move completes, **Then** the user is notified of the original filename and the new renamed filename.

---

### Edge Cases

- What happens when the provided folder path does not exist or is inaccessible?
- How does the app handle files with no extension or unrecognized extensions?
- What happens when the user provides a path to a system-critical or read-only folder?
- How are symbolic links within the folder treated?
- What happens when the target folder is empty?
- How are files handled that are currently open or locked by another process?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST accept a folder path as input from the user
- **FR-002**: System MUST validate that the provided folder path exists and is accessible before processing; display a clear error if not
- **FR-003**: System MUST categorize files into subfolders based on file type determined by file extension, using a predefined set of category mappings (e.g., Images: jpg/png/gif/svg, Documents: pdf/docx/txt, Videos: mp4/mov/avi, Audio: mp3/wav/flac, Archives: zip/tar/gz, Code: py/js/ts/java/etc., Others: unrecognized or no extension)
- **FR-004**: System MUST create subfolders within the target folder when they do not already exist
- **FR-005**: System MUST move all top-level files in the provided folder into their appropriate subfolders
- **FR-006**: System MUST provide a preview (dry-run) mode showing the planned destination of every file before executing any moves
- **FR-007**: System MUST handle filename conflicts by automatically renaming the incoming file (e.g., appending a counter suffix) rather than overwriting existing files
- **FR-008**: System MUST process only top-level files in the provided folder; files already inside subfolders are not moved
- **FR-009**: System MUST display a completion summary showing total files processed, count per category, and any files that could not be moved
- **FR-010**: System MUST report individually any files that could not be moved (e.g., due to permissions or file locks) and continue processing remaining files

### Key Entities

- **Folder**: The target directory provided by the user; contains unorganized files to be processed
- **File**: An individual item within the folder identified by its name and extension; the unit that is categorized and moved
- **Category**: A named classification group (e.g., Images, Documents, Videos) that maps to a destination subfolder
- **Subfolder**: A directory created within the target folder to house files of a specific category
- **Categorization Rule**: The mapping between file extensions and categories used to determine each file's destination

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user can organize a folder containing 100 mixed files in under 10 seconds
- **SC-002**: 100% of top-level files in the target folder are either moved to a subfolder or explicitly reported as failed — no files are silently skipped
- **SC-003**: Zero files are lost or overwritten during organization; all naming conflicts are resolved automatically with user notification
- **SC-004**: 90% of users can successfully organize a folder on their first attempt without consulting documentation
- **SC-005**: The preview mode accurately reflects every file move the actual run will perform, with zero discrepancies between preview and execution

## Assumptions

- The app is a command-line interface (CLI) tool that runs on the user's local machine
- Files are categorized based on their file extension using a sensible default mapping covering the most common types
- Only top-level files in the provided folder are processed; files already inside subfolders are left untouched
- Symbolic links within the target folder are not followed or moved
- The user has read and write permissions for the target folder; the app does not attempt to escalate permissions
- Files currently open or locked by another process may fail to move; these are reported individually and the app continues
- The app only moves files — it never deletes any files
- Files with no extension or unrecognized extensions are placed into an "Others" subfolder
