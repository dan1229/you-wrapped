"""
Analyzer Registry for Digital Life Wrapped
Provides extensible registration and discovery of analyzers
"""

from typing import Dict, Any, Type, List, Optional
from abc import ABC, abstractmethod
import importlib
import inspect


class BaseAnalyzer(ABC):
    """
    Base class for all analyzers in the Digital Life Wrapped system.
    All custom analyzers should inherit from this class.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = self.__class__.__name__

    @abstractmethod
    def analyze(self, data: Any) -> Dict[str, Any]:
        """
        Main analysis method that all analyzers must implement.

        Args:
            data: Input data in the format expected by the analyzer

        Returns:
            Dictionary containing analysis results
        """
        pass

    @property
    @abstractmethod
    def supported_data_types(self) -> List[str]:
        """Return list of data types this analyzer can process."""
        pass

    @property
    @abstractmethod
    def required_fields(self) -> List[str]:
        """Return list of required fields in the input data."""
        pass

    def validate_data(self, data: Any) -> bool:
        """
        Validate that the input data is suitable for this analyzer.

        Args:
            data: Input data to validate

        Returns:
            True if data is valid, False otherwise
        """
        # Default validation - subclasses can override
        return data is not None

    def get_config_schema(self) -> Dict[str, Any]:
        """
        Return the configuration schema for this analyzer.
        This helps with dynamic configuration generation.
        """
        return {}


class AnalyzerRegistry:
    """
    Registry for managing and discovering analyzers in the Digital Life Wrapped system.
    Supports dynamic registration, discovery, and instantiation of analyzers.
    """

    def __init__(self):
        self._analyzers: Dict[str, Type[BaseAnalyzer]] = {}
        self._analyzer_configs: Dict[str, Dict[str, Any]] = {}
        self._data_type_mappings: Dict[str, List[str]] = {}

        # Register built-in analyzers
        self._register_builtin_analyzers()

    def register_analyzer(
        self,
        analyzer_class: Type[BaseAnalyzer],
        name: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Register a new analyzer class.

        Args:
            analyzer_class: The analyzer class to register
            name: Optional name for the analyzer (uses class name if not provided)
            config: Optional default configuration for the analyzer
        """
        if not issubclass(analyzer_class, BaseAnalyzer):
            raise ValueError(
                f"Analyzer class {analyzer_class.__name__} must inherit from BaseAnalyzer"
            )

        analyzer_name = name or analyzer_class.__name__
        self._analyzers[analyzer_name] = analyzer_class
        self._analyzer_configs[analyzer_name] = config or {}

        # Update data type mappings
        try:
            # Create temporary instance to get supported data types
            temp_instance = analyzer_class()
            supported_types = temp_instance.supported_data_types
            for data_type in supported_types:
                if data_type not in self._data_type_mappings:
                    self._data_type_mappings[data_type] = []
                if analyzer_name not in self._data_type_mappings[data_type]:
                    self._data_type_mappings[data_type].append(analyzer_name)
        except Exception as e:
            print(
                f"Warning: Could not get supported data types for {analyzer_name}: {e}"
            )

        print(f"Registered analyzer: {analyzer_name}")

    def unregister_analyzer(self, name: str) -> bool:
        """
        Unregister an analyzer.

        Args:
            name: Name of the analyzer to unregister

        Returns:
            True if analyzer was successfully unregistered, False if not found
        """
        if name not in self._analyzers:
            return False

        # Remove from main registry
        del self._analyzers[name]
        if name in self._analyzer_configs:
            del self._analyzer_configs[name]

        # Remove from data type mappings
        for data_type, analyzer_names in self._data_type_mappings.items():
            if name in analyzer_names:
                analyzer_names.remove(name)

        print(f"Unregistered analyzer: {name}")
        return True

    def get_analyzer(
        self, name: str, config: Optional[Dict[str, Any]] = None
    ) -> Optional[BaseAnalyzer]:
        """
        Get an instance of a registered analyzer.

        Args:
            name: Name of the analyzer
            config: Optional configuration to override defaults

        Returns:
            Analyzer instance or None if not found
        """
        if name not in self._analyzers:
            print(f"Analyzer '{name}' not found in registry")
            return None

        try:
            analyzer_class = self._analyzers[name]
            # Merge default config with provided config
            final_config = self._analyzer_configs.get(name, {}).copy()
            if config:
                final_config.update(config)

            return analyzer_class(final_config)
        except Exception as e:
            print(f"Error creating analyzer '{name}': {e}")
            return None

    def get_analyzers_for_data_type(self, data_type: str) -> List[str]:
        """
        Get list of analyzer names that can process a specific data type.

        Args:
            data_type: The data type to find analyzers for

        Returns:
            List of analyzer names
        """
        return self._data_type_mappings.get(data_type, [])

    def get_all_analyzer_names(self) -> List[str]:
        """Get list of all registered analyzer names."""
        return list(self._analyzers.keys())

    def get_analyzer_info(self, name: str) -> Optional[Dict[str, Any]]:
        """
        Get information about a registered analyzer.

        Args:
            name: Name of the analyzer

        Returns:
            Dictionary with analyzer information or None if not found
        """
        if name not in self._analyzers:
            return None

        analyzer_class = self._analyzers[name]
        try:
            # Create temporary instance to get metadata
            temp_instance = analyzer_class()
            return {
                "name": name,
                "class_name": analyzer_class.__name__,
                "module": analyzer_class.__module__,
                "supported_data_types": temp_instance.supported_data_types,
                "required_fields": temp_instance.required_fields,
                "config_schema": temp_instance.get_config_schema(),
                "default_config": self._analyzer_configs.get(name, {}),
                "docstring": analyzer_class.__doc__,
            }
        except Exception as e:
            print(f"Error getting info for analyzer '{name}': {e}")
            return {
                "name": name,
                "class_name": analyzer_class.__name__,
                "module": analyzer_class.__module__,
                "error": str(e),
            }

    def discover_analyzers(self, module_paths: List[str]) -> int:
        """
        Discover and register analyzers from specified module paths.

        Args:
            module_paths: List of module paths to search for analyzers

        Returns:
            Number of analyzers discovered and registered
        """
        discovered_count = 0

        for module_path in module_paths:
            try:
                module = importlib.import_module(module_path)

                # Find all classes in the module that inherit from BaseAnalyzer
                for name, obj in inspect.getmembers(module, inspect.isclass):
                    if (
                        issubclass(obj, BaseAnalyzer)
                        and obj is not BaseAnalyzer
                        and name not in self._analyzers
                    ):

                        self.register_analyzer(obj)
                        discovered_count += 1

            except ImportError as e:
                print(f"Could not import module '{module_path}': {e}")
            except Exception as e:
                print(f"Error discovering analyzers in '{module_path}': {e}")

        return discovered_count

    def register_from_config(self, config_data: Dict[str, Any]) -> int:
        """
        Register analyzers from configuration data.

        Args:
            config_data: Configuration dictionary with analyzer definitions

        Returns:
            Number of analyzers registered
        """
        registered_count = 0
        analyzers_config = config_data.get("analyzers", {})

        for analyzer_name, analyzer_config in analyzers_config.items():
            try:
                module_path = analyzer_config.get("module")
                class_name = analyzer_config.get("class")
                config = analyzer_config.get("config", {})

                if not module_path or not class_name:
                    print(
                        f"Skipping analyzer '{analyzer_name}': missing module or class"
                    )
                    continue

                # Import the module and get the class
                module = importlib.import_module(module_path)
                analyzer_class = getattr(module, class_name)

                self.register_analyzer(analyzer_class, analyzer_name, config)
                registered_count += 1

            except Exception as e:
                print(f"Error registering analyzer '{analyzer_name}': {e}")

        return registered_count

    def _register_builtin_analyzers(self) -> None:
        """Register built-in analyzers."""
        try:
            # Register built-in analyzers dynamically
            builtin_modules = [
                "src.analyzers.content_categorizer",
                "src.analyzers.workout_analyzer",
                "src.analyzers.journal_analyzer",
                "src.analyzers.task_analyzer",
                "src.analyzers.project_analyzer",
                "src.analyzers.daily_insights_analyzer",
            ]

            self.discover_analyzers(builtin_modules)

        except Exception as e:
            print(f"Warning: Could not register some built-in analyzers: {e}")

    def generate_config_template(self) -> Dict[str, Any]:
        """
        Generate a configuration template for all registered analyzers.

        Returns:
            Dictionary with configuration template
        """
        template = {"analyzers": {}}

        for name, analyzer_class in self._analyzers.items():
            try:
                temp_instance = analyzer_class()
                template["analyzers"][name] = {
                    "module": analyzer_class.__module__,
                    "class": analyzer_class.__name__,
                    "enabled": True,
                    "config": temp_instance.get_config_schema(),
                    "supported_data_types": temp_instance.supported_data_types,
                    "required_fields": temp_instance.required_fields,
                    "description": analyzer_class.__doc__ or "No description available",
                }
            except Exception as e:
                print(f"Could not generate template for {name}: {e}")

        return template


# Global registry instance
analyzer_registry = AnalyzerRegistry()
