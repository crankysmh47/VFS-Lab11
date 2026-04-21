# User Guide: Advanced Virtual File System (VFS)

Welcome to the **VFS Core - Advanced Lab Environment**. This guide provides a comprehensive manual for navigating and managing your virtual storage.

## 🏁 Getting Started

The VFS simulates a persistent disk environment. All changes are saved to `sample.dat` upon a clean exit.

1.  **Launch the System**:
    ```bash
    python src/vfs.py
    ```
2.  **Environment Check**: Upon startup, the system will notify you if it restored a previous session or formatted a new disk.

---

## 📁 Navigation & Directory Management

The system uses a hierarchical structure similar to Unix/Windows.

### Commands
*   **`ls` / `dir`**: Displays a detailed view of the current directory, including object types, sizes (for files), and creation timestamps.
*   **`mkdir <name>` / `md <name>`**: Creates a new subdirectory.
*   **`chdir <path>` / `cd <path>`**:
    *   `cd folder`: Enter a folder.
    *   `cd ..`: Go to the parent directory.
    *   `cd /`: Return to the root directory.

---

## 📝 File Operations

Files are stored using **Indexed Allocation**, meaning their data blocks can be scattered physically but appear contiguous logically.

### Lifecycle
1.  **Creation**: Use `create filename.txt`.
2.  **Opening**: You must `open filename.txt` before reading or writing. The system tracks the "active file" for you.
3.  **Writing**: Use `write Your text here`. This appends data to the end of the file.
4.  **Reading**: Use `read` to view the contents of the currently open file.
5.  **Closing**: Use `close filename.txt` to flush all changes and release the file descriptor.

---

## 🛠️ Advanced Utilities

### Physical Disk Mapping
Use the **`map`** command to see exactly how your files occupy physical space.
*   The output displays a grid of blocks.
*   **█** (Solid) indicates an allocated block.
*   **░** (Dotted) indicates a free block.
*   This is useful for understanding fragmentation and disk saturation.

### Manipulation
*   **`move <src> <dst>` / `mv <src> <dst>`**: Renames a file or directory.
*   **`delete <name>` / `rm <name>`**: Removes a file. Directories must be empty before deletion.

---

## 💡 Example Session

```bash
/ $ md projects
/ $ cd projects
/projects $ create notes.log
/projects $ open notes.log
ℹ INFO: Active file descriptor: notes.log
/projects $ write Initial research complete.
✔ SUCCESS: Bytes committed.
/projects $ read
FILE CONTENTS:
Initial research complete.
/projects $ map
--- Physical Disk Layout ---
Usage: 1/1024 blocks (0.1%)
██ ░░ ░░ ░░ ░░ ...
/projects $ exit
✔ SUCCESS: State synchronized. Goodbye!
```

---
*Note: Metadata such as `accessed_at` and `modified_at` is tracked internally to ensure high-fidelity simulation.*
