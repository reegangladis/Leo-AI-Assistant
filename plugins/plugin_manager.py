import os
import importlib.util
import inspect
from agent.tool import Tool

class PluginManager:
    """Loads Python plugin modules dynamically at runtime and registers their tools."""
    
    PLUGINS_DIR = "plugins"

    def __init__(self, registry):
        self.registry = registry

    def load_plugins(self) -> list:
        """Scans plugins/ and registers any subclasses of Tool into the ToolRegistry."""
        if not os.path.exists(self.PLUGINS_DIR):
            os.makedirs(self.PLUGINS_DIR, exist_ok=True)
            return []

        registered_tools = []
        
        # Scan folder for .py files
        for filename in os.listdir(self.PLUGINS_DIR):
            if filename.endswith(".py") and filename != "__init__.py":
                module_name = filename[:-3]
                filepath = os.path.join(self.PLUGINS_DIR, filename)
                
                try:
                    # Dynamically load the python module
                    spec = importlib.util.spec_from_file_location(module_name, filepath)
                    if spec and spec.loader:
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        
                        # Inspect for classes implementing Tool interface
                        for cls_name, cls in inspect.getmembers(module, inspect.isclass):
                            if issubclass(cls, Tool) and cls is not Tool:
                                # Get custom name attribute, fallback to lowercase class name
                                tool_id = getattr(cls, "name", cls_name.lower())
                                tool_instance = cls()
                                
                                # Register tool in registry
                                self.registry.register(tool_id, tool_instance)
                                registered_tools.append(tool_id)
                                print(f"Plugin Tool Loaded: '{tool_id}'")
                except Exception as e:
                    print(f"Error loading plugin file '{filename}': {e}")
                    
        return registered_tools
