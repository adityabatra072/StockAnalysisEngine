import pandas as pd
import math
import numpy as np

class JSONCleaner:
    """
    A dedicated module to clean a Python data structure to make it JSON serializable.
    This is the final step before sending data to the frontend.
    """
    def clean(self, data_structure):
        """
        Public method to start the cleaning process.
        """
        return self._recursively_clean(data_structure)

    def _recursively_clean(self, data_structure):
        """
        Recursively traverses a data structure (dict, list) and replaces non-JSON-serializable
        values (like NaN, inf, NaT) with None. It also converts numpy types to standard Python types.
        """
        if isinstance(data_structure, dict):
            return {key: self._recursively_clean(value) for key, value in data_structure.items()}
        if isinstance(data_structure, list):
            return [self._recursively_clean(item) for item in data_structure]
        
        # Handle specific non-serializable float values
        if isinstance(data_structure, float) and (math.isnan(data_structure) or math.isinf(data_structure)):
            return None
        # Handle pandas' "Not a Time" type
        if pd.isna(data_structure):
            return None
        # Convert numpy-specific integer types to standard Python int
        if isinstance(data_structure, (np.int64, np.int32, np.int16, np.int8)):
            return int(data_structure)
        # Convert numpy-specific float types to standard Python float
        if isinstance(data_structure, (np.float64, np.float32, np.float16)):
            return float(data_structure)
            
        return data_structure
