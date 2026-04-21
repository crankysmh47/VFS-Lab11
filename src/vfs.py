import os
import math
import pickle
import sys
from datetime import datetime

# Block configurations
BLOCK_SIZE = 64
TOTAL_BLOCKS = 1024  # 64KB total virtual disk size

class Console:
    """Helper class for colorized terminal output."""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

    @staticmethod
    def success(msg): print(f"{Console.GREEN}[OK] SUCCESS: {msg}{Console.ENDC}")
    @staticmethod
    def error(msg): print(f"{Console.FAIL}[ERR] ERROR: {msg}{Console.ENDC}")
    @staticmethod
    def info(msg): print(f"{Console.CYAN}[INFO] INFO: {msg}{Console.ENDC}")
    @staticmethod
    def warn(msg): print(f"{Console.WARNING}[WARN] WARNING: {msg}{Console.ENDC}")
    @staticmethod
    def header(msg): print(f"{Console.HEADER}{Console.BOLD}{msg}{Console.ENDC}")

class FileObject:
    def __init__(self, fs, node, filepath, mode):
        self.fs = fs
        self.node = node
        self.filepath = filepath
        self.mode = mode
        self.cursor = 0 if mode == 'r' else node['size']
        self.is_open = True
        self.node['accessed_at'] = datetime.now()

    def _logical_to_physical(self, offset):
        block_index = offset // BLOCK_SIZE
        block_offset = offset % BLOCK_SIZE
        physical_block = self.node['blocks'][block_index]
        return (physical_block * BLOCK_SIZE) + block_offset

    def Write_to_file(self, text, write_at=None):
        if not self.is_open:
            raise Exception("File is closed.")
        
        data = text.encode('utf-8')
        start_pos = self.node['size'] if write_at is None else write_at
        required_size = max(self.node['size'], start_pos + len(data))
        
        required_blocks = math.ceil(required_size / BLOCK_SIZE)
        while len(self.node['blocks']) < required_blocks:
            new_block = self.fs._allocate_block()
            self.node['blocks'].append(new_block)
        
        self.node['size'] = required_size
        self.node['modified_at'] = datetime.now()

        bytes_written = 0
        while bytes_written < len(data):
            logical_pos = start_pos + bytes_written
            block_index = logical_pos // BLOCK_SIZE
            block_offset = logical_pos % BLOCK_SIZE
            physical_block = self.node['blocks'][block_index]

            chunk_size = min(BLOCK_SIZE - block_offset, len(data) - bytes_written)
            physical_addr = (physical_block * BLOCK_SIZE) + block_offset
            
            self.fs.disk[physical_addr : physical_addr + chunk_size] = data[bytes_written : bytes_written + chunk_size]
            bytes_written += chunk_size

    def Read_from_file(self, start=0, size=None):
        if not self.is_open:
            raise Exception("File is closed.")
        
        self.node['accessed_at'] = datetime.now()
        
        if size is None:
            size = self.node['size'] - start
        
        size = min(size, self.node['size'] - start)
        if size <= 0: return ""

        data = bytearray()
        bytes_read = 0
        while bytes_read < size:
            logical_pos = start + bytes_read
            block_index = logical_pos // BLOCK_SIZE
            block_offset = logical_pos % BLOCK_SIZE
            physical_block = self.node['blocks'][block_index]

            chunk_size = min(BLOCK_SIZE - block_offset, size - bytes_read)
            physical_addr = (physical_block * BLOCK_SIZE) + block_offset
            
            data.extend(self.fs.disk[physical_addr : physical_addr + chunk_size])
            bytes_read += chunk_size
            
        return data.decode('utf-8', errors='ignore')

    def Move_within_file(self, start, size, target):
        if not self.is_open: raise Exception("File is closed.")
        data = self.Read_from_file(start, size)
        self.Write_to_file(data, write_at=target)

    def Truncate_file(self, maxSize):
        if not self.is_open: raise Exception("File is closed.")
        if maxSize >= self.node['size']: return
        
        required_blocks = math.ceil(maxSize / BLOCK_SIZE)
        blocks_to_free = self.node['blocks'][required_blocks:]
        
        for b in blocks_to_free:
            self.fs.free_blocks.add(b)
            
        self.node['blocks'] = self.node['blocks'][:required_blocks]
        self.node['size'] = maxSize
        self.node['modified_at'] = datetime.now()


class FileSystem:
    def __init__(self, disk_file="sample.dat"):
        self.disk_file = disk_file
        self.open_files = {}
        
        if os.path.exists(self.disk_file):
            self._load_disk()
        else:
            self._format_disk()

    def _format_disk(self):
        Console.info("Initializing virtual storage...")
        self.disk = bytearray(BLOCK_SIZE * TOTAL_BLOCKS)
        self.free_blocks = set(range(TOTAL_BLOCKS))
        self.root = {'type': 'dir', 'contents': {}, 'created_at': datetime.now()}
        self.current_path = []
        Console.success(f"System formatted: {TOTAL_BLOCKS} blocks @ {BLOCK_SIZE}B each.")
        
    def _save_disk(self):
        # Ensure all open files are closed before saving
        open_names = list(self.open_files.keys())
        for name in open_names:
            self.Close(name)
            
        with open(self.disk_file, 'wb') as f:
            pickle.dump((self.root, self.free_blocks, self.disk), f)

    def _load_disk(self):
        try:
            with open(self.disk_file, 'rb') as f:
                self.root, self.free_blocks, self.disk = pickle.load(f)
            self.current_path = []
            Console.success(f"Restored file system from {self.disk_file}")
        except Exception as e:
            Console.error(f"Failed to load disk mapping: {e}")
            self._format_disk()

    def _allocate_block(self):
        if not self.free_blocks: raise Exception("Disk is fully saturated!")
        return self.free_blocks.pop()

    def _get_pwd_node(self):
        curr = self.root
        for p in self.current_path:
            curr = curr['contents'][p]
        return curr

    def Create(self, fName):
        pwd = self._get_pwd_node()
        if fName in pwd['contents']:
            Console.error(f"Object '{fName}' already exists.")
            return
        now = datetime.now()
        pwd['contents'][fName] = {
            'type': 'file',
            'size': 0,
            'blocks': [],
            'created_at': now,
            'modified_at': now,
            'accessed_at': now
        }
        Console.success(f"Empty file '{fName}' created.")

    def Delete(self, fName):
        pwd = self._get_pwd_node()
        if fName not in pwd['contents']:
            Console.error("Target missing.")
            return
        
        node = pwd['contents'][fName]
        if node['type'] == 'dir' and node['contents']:
            Console.error("Directory not empty.")
            return

        if node['type'] == 'file':
            for b in node['blocks']:
                self.free_blocks.add(b)
        
        del pwd['contents'][fName]
        Console.success(f"'{fName}' deleted.")

    def Mkdir(self, dirName):
        pwd = self._get_pwd_node()
        if dirName in pwd['contents']:
            Console.error(f"'{dirName}' already exists.")
            return
        pwd['contents'][dirName] = {'type': 'dir', 'contents': {}, 'created_at': datetime.now()}
        Console.success(f"Directory '{dirName}' created.")

    def chDir(self, dirName):
        if dirName == '..':
            if len(self.current_path) > 0: self.current_path.pop()
        elif dirName == '/':
            self.current_path = []
        else:
            pwd = self._get_pwd_node()
            if dirName in pwd['contents'] and pwd['contents'][dirName]['type'] == 'dir':
                self.current_path.append(dirName)
            else:
                Console.error("Path not found.")

    def Move(self, source, target):
        pwd = self._get_pwd_node()
        if source not in pwd['contents']:
            Console.error("Source missing.")
            return
        node = pwd['contents'].pop(source)
        pwd['contents'][target] = node
        Console.success(f"Renamed '{source}' to '{target}'")

    def Open(self, fName, mode='r'):
        pwd = self._get_pwd_node()
        if fName not in pwd['contents'] or pwd['contents'][fName]['type'] != 'file':
            Console.error("File not found.")
            return None
        file_obj = FileObject(self, pwd['contents'][fName], fName, mode)
        self.open_files[fName] = file_obj
        return file_obj

    def Close(self, fName):
        if fName in self.open_files:
            self.open_files[fName].is_open = False
            del self.open_files[fName]
            Console.info(f"Closed '{fName}' and flushed buffers.")
        self._save_disk()

    def show_memory_map(self):
        Console.header("\n--- Physical Disk Layout ---")
        used = TOTAL_BLOCKS - len(self.free_blocks)
        usage_pct = (used / TOTAL_BLOCKS) * 100
        print(f"Usage: {used}/{TOTAL_BLOCKS} blocks ({usage_pct:.1f}%)")
        
        map_str = ""
        # 16 blocks per line for a clean grid
        for i in range(256): # Only show first 256 for brevity unless many blocks used
            if i in self.free_blocks:
                map_str += ".. " # Empty block
            else:
                map_str += f"{Console.GREEN}##{Console.ENDC} " # Used block
            
            if (i+1) % 16 == 0: map_str += "\n"
        
        if TOTAL_BLOCKS > 256:
            map_str += "... (Additional blocks truncated) ...\n"
            
        print(map_str)
        Console.info("Legend: .. = Free, ## = Allocated")


def print_help():
    Console.header("Available Commands:")
    help_list = [
        ("ls/dir", "List contents"),
        ("create <file>", "New empty file"),
        ("mkdir/md <dir>", "New directory"),
        ("chdir/cd <dir>", "Change directory"),
        ("open <file>", "Open file for read/write"),
        ("write <text>", "Append text to open file"),
        ("read", "Display open file contents"),
        ("close <file>", "Close/Save file"),
        ("move/mv <src> <dst>", "Rename/Move"),
        ("delete/rm <file>", "Delete file"),
        ("map", "Disk layout visualization"),
        ("exit/quit", "Save and exit")
    ]
    for cmd, desc in help_list:
        print(f"  {Console.BLUE}{cmd:<20}{Console.ENDC} {desc}")

if __name__ == "__main__":
    fs = FileSystem()
    Console.header("VFS Core - Advanced Lab Environment")
    Console.info("Type 'help' for command list.")
    
    current_file = None
    
    while True:
        path_str = "/" + "/".join(fs.current_path)
        prompt = f"{Console.CYAN}{path_str}{Console.ENDC} $ "
        try:
            line = input(prompt).strip().split()
        except (EOFError, KeyboardInterrupt):
            fs._save_disk()
            break
            
        if not line: continue
        
        action = line[0].lower()
        args = line[1:]

        try:
            if action in ['exit', 'quit']:
                fs._save_disk()
                Console.success("State synchronized. Goodbye!")
                break
            elif action in ['ls', 'dir']:
                pwd = fs._get_pwd_node()
                print(f"{'TYPE':<6} {'NAME':<20} {'SIZE':<10} {'CREATED'}")
                print("-" * 60)
                for name, item in pwd['contents'].items():
                    itype = item['type'].upper()
                    isize = f"{item.get('size', 0)}B" if itype == 'FILE' else '-'
                    icreate = item['created_at'].strftime("%Y-%m-%d %H:%M")
                    print(f"[{itype:<4}] {name:<20} {isize:<10} {icreate}")
            elif action == 'create': fs.Create(args[0])
            elif action in ['mkdir', 'md']: fs.Mkdir(args[0])
            elif action in ['chdir', 'cd']: fs.chDir(args[0])
            elif action in ['move', 'mv', 'rn']: fs.Move(args[0], args[1])
            elif action in ['delete', 'rm']: fs.Delete(args[0])
            elif action == 'open':
                current_file = fs.Open(args[0])
                if current_file: Console.info(f"Active file descriptor: {args[0]}")
            elif action == 'close':
                fs.Close(args[0])
                current_file = None
            elif action == 'write':
                if current_file:
                    current_file.Write_to_file(" ".join(args))
                    Console.success("Bytes committed.")
                else: Console.error("No active file descriptor.")
            elif action == 'read':
                if current_file:
                    data = current_file.Read_from_file()
                    print(f"{Console.BOLD}FILE CONTENTS:{Console.ENDC}")
                    print(data)
                else: Console.error("No active file descriptor.")
            elif action == 'map':
                fs.show_memory_map()
            elif action == 'help':
                print_help()
            else:
                Console.warn(f"Command '{action}' not recognized. Type 'help'.")
        except IndexError:
            Console.error("Missing arguments for command.")
        except Exception as e:
            Console.error(str(e))
