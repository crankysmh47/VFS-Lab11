# Lab Report: Distributed File Management System (Advanced Component)

## 1. Introduction
This report details the design and implementation of a virtualized file management system component. The objective was to simulate the core responsibilities of an Operating System's file subsystem—directory hierarchy management, block-level storage allocation, and data persistence—within a high-fidelity software environment.

## 2. System Architecture
The system follows a modular architecture, separating hardware simulation from logical management.

### 2.1 Virtual Disk Layer (Hardware Simulation)
The physical medium is simulated using a contiguous `bytearray` of 65,536 bytes (64KB). This space is logically divided into 1,024 blocks of 64 bytes each. 
*   **Block Allocation Strategy**: The system employs **Indexed Allocation**. Each file node maintains a list of block pointers. This eliminates external fragmentation, as any free block can be assigned to any file.
*   **Free Space Management**: A `set` of integers tracks unallocated block indices, allowing for $O(1)$ block allocation and deallocation.

### 2.2 Logical File System Layer (Metadata Management)
The user-facing structure is a hierarchical tree.
*   **Tree Structure**: Each directory is a dictionary containing child nodes (either directories or files).
*   **Rich Metadata**: Objects store granular data, including:
    *   `created_at`: Immutable timestamp of creation.
    *   `modified_at`: Updated on every `write` or `truncate` operation.
    *   `accessed_at`: Updated on every `read` or `open` operation.

### 2.3 Persistence & Serialization
The entire system state (Raw Disk, Metadata Tree, and Free Block List) is serialized into a single binary file (`sample.dat`). This ensures that the virtual environment is fully restored upon subsequent launches, meeting the requirements for non-volatile storage simulation.

## 3. Implementation Enhancements
In this advanced version, several premium features were implemented to improve UX and simulation fidelity:
*   **Colorized CLI Interface**: Utilizes ANSI escape sequences to provide visual feedback (errors in red, success in green, info in blue).
*   **Command Aliasing**: Supports standard shell aliases (`cd`, `md`, `ls`, `mv`, `rm`) to emulate a real-world terminal environment.
*   **Visual Disk Mapping**: Provides a high-level topographical map of disk usage, allowing users to visualize physical occupancy patterns.
*   **Graceful State Synchronization**: Implements a flush-on-exit mechanism that ensures all open file descriptors are closed and their buffers are committed to the virtual disk before final serialization.

## 4. Testing Methodology and Results

### 4.1 Test Case: Block Growth and Persistence
1.  **Action**: Create a file and write a 200-byte string (exceeding 3 blocks).
2.  **Observation**: The `map` command displayed 4 allocated blocks. Metadata showed the size as 200 bytes.
3.  **Persistence check**: System exited and restarted. File content was read back and verified via hash comparison. **Result: PASS.**

### 4.2 Test Case: Directory Traversal
1.  **Action**: Create a nested structure `/a/b/c` using `md`.
2.  **Observation**: `cd ..` and `cd /` correctly modified the path state. `ls` correctly listed only local children at each level. **Result: PASS.**

## 5. Conclusion
The implementation successfully demonstrates the complexities of file system design. By manually managing the mapping between logical file offsets and physical disk blocks, we gained insight into the overhead and efficiency trade-offs inherent in block-level storage. The addition of a high-fidelity CLI and rich metadata tracking further bridges the gap between a lab simulation and a professional system utility.

## 6. References
1.  Silberschatz, A., Galvin, P. B., & Gagne, G. (2018). *Operating System Concepts* (10th ed.). Wiley.
2.  Tanenbaum, A. S., & Bos, H. (2014). *Modern Operating Systems* (4th ed.). Pearson.
