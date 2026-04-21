# 📂 Virtual File Management System (VFS)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A professional-grade functional prototype of a file management component for a distributed file system, developed for the **Distributed Algorithms and Architectures (DAA) Lab**.

This system simulates low-level operating system mechanics, including block-level storage, hierarchical directory management, and persistent state serialization within a single binary data file (`sample.dat`).

---

## ✨ Core Features
*   **📂 Hierarchical File System**: Full support for nested directories and tree-structured metadata.
*   **🧩 Indexed Block Allocation**: Simulates a 64KB virtual disk partitioned into 64-byte blocks, using an indexed mapping strategy.
*   **💾 State Persistence**: Automatically serializes the entire system state (directory tree, free block pool, and disk bytes) to `sample.dat` using Python's `pickle` library.
*   **🎨 Vibrant CLI**: Improved user experience with color-coded success/error messages and a clear command interface.
*   **🗺️ Physical Disk Mapping**: Visualizes the actual physical block allocation (Used vs. Free) on the virtual disk tray.
*   **🕒 Rich Metadata**: Tracks creation, modification, and last-access timestamps for all file system objects.

---

## 🚀 Getting Started

### 1. Prerequisites
Ensure you have [Python 3](https://www.python.org/downloads/) installed on your machine.

### 2. Installation
Clone the repository and enter the project directory:
```bash
git clone https://github.com/yourusername/Virtual-File-System.git
cd Virtual-File-System/src
```

### 3. Execution
Run the virtual shell:
```bash
python vfs.py
```

---

## 🛠️ Operating Commands
The system supports both standard full-name commands and common shell aliases:

| Command | Alias | Description |
| :--- | :--- | :--- |
| `ls` | `dir` | Lists contents of current directory with metadata. |
| `mkdir <name>` | `md` | Creates a new directory. |
| `chdir <name>` | `cd` | Changes current directory (supports `..` and `/`). |
| `create <name>` | - | Creates a new 0-byte file. |
| `open <name>` | - | Opens a file descriptor for read/write. |
| `write <text>` | - | Appends text to the open file. |
| `read` | - | Displays content of the open file. |
| `close <name>`| - | Closes the file and flushes changes to the virtual disk. |
| `move <src> <dst>`| `mv` | Renames or moves a file system object. |
| `delete <name>`| `rm` | Permanently deletes a file or empty directory. |
| `map` | - | Visualizes physical block allocation. |
| `exit` | `quit`| Safely synchronizes state and exits. |

---

## 🧠 System Architecture
The VFS is designed around two primary abstractions:
1.  **Simulated Disk**: A 64KB `bytearray` serving as raw storage.
2.  **Metadata Tree**: A hierarchical dictionary structure where each node describes a file or directory's properties and physical block pointers.

On exit, these structures are unified and serialized into `sample.dat`, ensuring seamless session recovery.

---

## 📚 Documentation
For deeper insights, refer to the following documents:
- 📖 [**User Guide**](docs/User_Guide.md): Detailed scenarios and command syntax.
- 🧪 [**Lab Report**](docs/Lab_Report.md): Academic analysis of design choices and test results.

---
*Developed for the University OS Laboratory Exercise.*
