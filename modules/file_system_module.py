import os
import shutil
import glob

class FileSystemModule:
    """Handles file operations (CRUD, move, copy, search) and opens Windows system folders."""

    @staticmethod
    def get_standard_path(folder_name: str) -> str:
        """Resolves shortcut names into standard Windows paths."""
        user_profile = os.environ.get("USERPROFILE", "C:\\")
        folder_name = folder_name.lower().strip()
        if folder_name in ["downloads", "download"]:
            return os.path.join(user_profile, "Downloads")
        elif folder_name in ["desktop", "desk"]:
            return os.path.join(user_profile, "Desktop")
        elif folder_name in ["documents", "document", "docs"]:
            return os.path.join(user_profile, "Documents")
        return None

    @staticmethod
    def open_folder(folder_name: str) -> str:
        """Opens target folder path in Windows File Explorer."""
        path = FileSystemModule.get_standard_path(folder_name)
        if not path:
            if os.path.exists(folder_name):
                path = folder_name
            else:
                return f"Path or folder '{folder_name}' could not be resolved."
        try:
            os.startfile(path)
            return f"Opened '{folder_name}' folder in Explorer."
        except Exception as e:
            return f"Failed to open directory: {e}"

    @staticmethod
    def create_file(path: str, content: str = "") -> str:
        """Creates a file at the specified absolute path."""
        try:
            dir_name = os.path.dirname(path)
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return f"Successfully created file at '{path}'."
        except Exception as e:
            return f"Failed to create file: {e}"

    @staticmethod
    def delete_file(path: str) -> str:
        """Deletes file or directory folder at path."""
        if not os.path.exists(path):
            return f"File '{path}' does not exist."
        try:
            if os.path.isdir(path):
                shutil.rmtree(path)
                return f"Deleted directory: '{path}'."
            else:
                os.remove(path)
                return f"Deleted file: '{path}'."
        except Exception as e:
            return f"Failed to delete: {e}"

    @staticmethod
    def rename_file(src: str, dest: str) -> str:
        """Renames a file from source to target path."""
        if not os.path.exists(src):
            return f"Source path '{src}' does not exist."
        try:
            os.rename(src, dest)
            return f"Renamed '{src}' to '{dest}'."
        except Exception as e:
            return f"Failed to rename: {e}"

    @staticmethod
    def move_file(src: str, dest_dir: str) -> str:
        """Moves file/folder to target directory."""
        if not os.path.exists(src):
            return f"Source path '{src}' does not exist."
        try:
            os.makedirs(dest_dir, exist_ok=True)
            shutil.move(src, dest_dir)
            return f"Moved '{src}' to '{dest_dir}'."
        except Exception as e:
            return f"Failed to move path: {e}"

    @staticmethod
    def copy_file(src: str, dest: str) -> str:
        """Copies file/folder to destination path."""
        if not os.path.exists(src):
            return f"Source path '{src}' does not exist."
        try:
            if os.path.isdir(src):
                shutil.copytree(src, dest)
                return f"Copied directory from '{src}' to '{dest}'."
            else:
                shutil.copy2(src, dest)
                return f"Copied file from '{src}' to '{dest}'."
        except Exception as e:
            return f"Failed to copy path: {e}"

    @staticmethod
    def search_files(directory: str, query: str) -> str:
        """Searches files matching query term in directory."""
        resolved_dir = FileSystemModule.get_standard_path(directory) or directory
        if not os.path.exists(resolved_dir):
            return f"Search directory '{resolved_dir}' does not exist."
        try:
            search_pattern = os.path.join(resolved_dir, f"*{query}*")
            matches = glob.glob(search_pattern, recursive=True)
            if not matches:
                return f"No matches found containing '{query}' in '{resolved_dir}'."
            
            # Format list output
            formatted = "\n".join(os.path.basename(m) for m in matches[:15])
            return f"🔍 Search results in '{directory}':\n{formatted}"
        except Exception as e:
            return f"Search failed: {e}"
