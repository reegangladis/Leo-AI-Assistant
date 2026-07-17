import os
import shutil
from agent.tool import Tool

class FileAssistantTool(Tool):
    """Agent tool wrapper for system file management operations."""
    
    def handle(self, action, parameters):
        try:
            if action == "move":
                src = parameters.get("source", "").strip('"\'')
                dst = parameters.get("destination", "").strip('"\'')
                if not os.path.isabs(src):
                    src = os.path.join(os.getcwd(), src)
                if not os.path.isabs(dst):
                    dst = os.path.join(os.getcwd(), dst)
                shutil.move(src, dst)
                return f"File moved successfully from {src} to {dst}."
                
            elif action == "copy":
                src = parameters.get("source", "").strip('"\'')
                dst = parameters.get("destination", "").strip('"\'')
                if not os.path.isabs(src):
                    src = os.path.join(os.getcwd(), src)
                if not os.path.isabs(dst):
                    dst = os.path.join(os.getcwd(), dst)
                if os.path.isdir(src):
                    shutil.copytree(src, dst)
                else:
                    shutil.copy(src, dst)
                return f"File copied successfully from {src} to {dst}."
                
            elif action == "rename":
                src = parameters.get("source", "").strip('"\'')
                new_name = parameters.get("new_name", "").strip('"\'')
                if not os.path.isabs(src):
                    src = os.path.join(os.getcwd(), src)
                parent = os.path.dirname(src)
                dst = os.path.join(parent, new_name)
                os.rename(src, dst)
                return f"File renamed from {src} to {new_name}."
                
            elif action == "delete":
                src = parameters.get("source", "").strip('"\'')
                if not os.path.isabs(src):
                    src = os.path.join(os.getcwd(), src)
                if os.path.isdir(src):
                    shutil.rmtree(src)
                else:
                    os.remove(src)
                return f"File '{src}' deleted successfully."
                
            elif action == "search":
                query = parameters.get("query", "").lower()
                dir_path = parameters.get("directory", os.getcwd()).strip('"\'')
                results = []
                for root, dirs, files in os.walk(dir_path):
                    if any(skip in root for skip in [".git", "venv", "__pycache__"]):
                        continue
                    for f in files:
                        if query in f.lower():
                            results.append(os.path.join(root, f))
                            if len(results) >= 20:
                                break
                    if len(results) >= 20:
                        break
                if results:
                    return "🔍 Found files matching query:\n" + "\n".join(f"- {r}" for r in results)
                return f"No files matching query '{query}' found in '{dir_path}'."
                
            elif action == "list_large":
                dir_path = parameters.get("directory", os.getcwd()).strip('"\'')
                limit_mb = int(parameters.get("threshold_mb", 50))
                large_files = []
                for root, dirs, files in os.walk(dir_path):
                    if any(skip in root for skip in [".git", "venv", "__pycache__"]):
                        continue
                    for f in files:
                        path = os.path.join(root, f)
                        try:
                            size_mb = os.path.getsize(path) / (1024 * 1024)
                            if size_mb >= limit_mb:
                                large_files.append((path, round(size_mb, 1)))
                        except Exception:
                            pass
                large_files = sorted(large_files, key=lambda x: x[1], reverse=True)[:15]
                if large_files:
                    return f"📂 Large Files (>= {limit_mb} MB):\n" + "\n".join(f"- {p} ({s} MB)" for p, s in large_files)
                return f"No files larger than {limit_mb} MB found in '{dir_path}'."
                
            elif action == "find_duplicates":
                dir_path = parameters.get("directory", os.getcwd()).strip('"\'')
                file_map = {}
                duplicates = []
                for root, dirs, files in os.walk(dir_path):
                    if any(skip in root for skip in [".git", "venv", "__pycache__"]):
                        continue
                    for f in files:
                        path = os.path.join(root, f)
                        try:
                            size = os.path.getsize(path)
                            key = (f, size)
                            if key in file_map:
                                duplicates.append((path, file_map[key]))
                            else:
                                file_map[key] = path
                        except Exception:
                            pass
                if duplicates:
                    return "👥 Duplicate files detected:\n" + "\n".join(f"- {dup} (matches {orig})" for dup, orig in duplicates[:10])
                return f"No duplicate files detected in '{dir_path}'."
                
        except Exception as e:
            return f"File assistant error: {e}"
        return f"Unknown file assistant action: {action}"
