"""
Change tracking utility for monitoring data modifications during cleaning.
Tracks cell modifications, row deletions, and maintains history for visualization.
"""
import pandas as pd
import numpy as np

class ChangeTracker:
    """Track modifications and deletions during cleaning"""
    
    def __init__(self, original_df):
        self.original_df = original_df.copy()
        self.modified_cells = set()  # (row_idx, col_name)
        self.modified_rows = set()   # row indices
        self.deleted_rows = []       # list of deleted row indices
        self.deleted_data = []       # actual deleted row data
    
    def track_modifications(self, df_before, df_after):
        """Track which cells were modified"""
        common_indices = df_before.index.intersection(df_after.index)
        
        for idx in common_indices:
            for col in df_before.columns:
                if col in df_after.columns:
                    try:
                        val_before = df_before.at[idx, col]
                        val_after = df_after.at[idx, col]
                        
                        if not self._values_equal(val_before, val_after):
                            self.modified_cells.add((idx, col))
                            self.modified_rows.add(idx)
                    except:
                        continue
    
    def track_deletions(self, df_before, df_after):
        """Track which rows were deleted"""
        deleted_indices = df_before.index.difference(df_after.index)
        
        for idx in deleted_indices.tolist():
            if idx not in self.deleted_rows:
                self.deleted_rows.append(idx)
                if idx in self.original_df.index:
                    self.deleted_data.append(self.original_df.loc[idx].to_dict())
    
    def _values_equal(self, val1, val2):
        """Check if two values are equal, handling NaN"""
        try:
            if pd.isna(val1) and pd.isna(val2): return True
            if pd.isna(val1) or pd.isna(val2): return False
            return val1 == val2
        except:
            return False
    
    def is_cell_modified(self, row_idx, col_name):
        return (row_idx, col_name) in self.modified_cells
    
    def is_row_modified(self, row_idx):
        return row_idx in self.modified_rows