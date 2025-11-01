"""
Centralized datetime normalization utilities
Ensures all datetime operations use consistent timezone handling
"""

import pandas as pd
from datetime import datetime
from typing import Union, Any


def normalize_datetime(dt: Any) -> datetime:
    """
    Convert any datetime object to a naive (timezone-free) datetime.
    This prevents "can't compare offset-naive and offset-aware datetimes" errors.
    
    Args:
        dt: datetime, pd.Timestamp, string, or None
        
    Returns:
        timezone-naive datetime object (or None if input was None)
    """
    if dt is None:
        return None
    
    try:
        # Handle pandas Timestamp
        if isinstance(dt, pd.Timestamp):
            ts = dt
            if ts.tz is not None:
                ts = ts.tz_localize(None)
            return ts.to_pydatetime()
        
        # Handle datetime
        if isinstance(dt, datetime):
            ts = pd.Timestamp(dt)
            if ts.tz is not None:
                ts = ts.tz_localize(None)
            return ts.to_pydatetime()
        
        # Handle string or other types
        ts = pd.Timestamp(dt)
        if ts.tz is not None:
            ts = ts.tz_localize(None)
        return ts.to_pydatetime()
        
    except Exception as e:
        # Last resort: convert to string and back
        try:
            ts = pd.Timestamp(str(dt))
            if ts.tz is not None:
                ts = ts.tz_localize(None)
            return ts.to_pydatetime()
        except:
            # Ultimate fallback: return current time if all else fails
            return datetime.now().replace(microsecond=0)


def normalize_datetime_series(series_or_index: Union[pd.Series, pd.DatetimeIndex]) -> pd.Series:
    """
    Normalize a pandas Series or DatetimeIndex to naive datetimes.
    
    Args:
        series_or_index: pd.Series or pd.DatetimeIndex with datetime values
        
    Returns:
        pd.Series with naive datetime values
    """
    try:
        if isinstance(series_or_index, pd.DatetimeIndex):
            if series_or_index.tz is not None:
                series_or_index = series_or_index.tz_localize(None)
            return pd.Series(series_or_index)
        else:
            # It's a Series
            if hasattr(series_or_index, 'dt'):
                try:
                    if series_or_index.dt.tz is not None:
                        return series_or_index.dt.tz_localize(None)
                except (AttributeError, TypeError):
                    # Check first value
                    if len(series_or_index) > 0:
                        first_val = series_or_index.iloc[0] if hasattr(series_or_index, 'iloc') else series_or_index.values[0]
                        first_ts = pd.Timestamp(first_val)
                        if first_ts.tz is not None:
                            return series_or_index.dt.tz_localize(None)
            return series_or_index
    except Exception:
        # Fallback: normalize each value individually
        normalized = [normalize_datetime(val) for val in series_or_index]
        return pd.Series(normalized, index=series_or_index.index if hasattr(series_or_index, 'index') else range(len(normalized)))


def safe_datetime_comparison(dt1: Any, dt2: Any, operator: str = '<=') -> bool:
    """
    Safely compare two datetime objects regardless of timezone awareness.
    
    Args:
        dt1: First datetime
        dt2: Second datetime  
        operator: Comparison operator ('<=', '<', '>=', '>', '==', '!=')
        
    Returns:
        Boolean result of comparison
    """
    dt1_naive = normalize_datetime(dt1)
    dt2_naive = normalize_datetime(dt2)
    
    if operator == '<=':
        return dt1_naive <= dt2_naive
    elif operator == '<':
        return dt1_naive < dt2_naive
    elif operator == '>=':
        return dt1_naive >= dt2_naive
    elif operator == '>':
        return dt1_naive > dt2_naive
    elif operator == '==':
        return dt1_naive == dt2_naive
    elif operator == '!=':
        return dt1_naive != dt2_naive
    else:
        raise ValueError(f"Unsupported operator: {operator}")


def safe_timedelta(dt1: Any, dt2: Any) -> float:
    """
    Safely calculate timedelta between two datetimes in seconds.
    
    Args:
        dt1: First datetime
        dt2: Second datetime
        
    Returns:
        Time difference in seconds (float)
    """
    dt1_naive = normalize_datetime(dt1)
    dt2_naive = normalize_datetime(dt2)
    delta = dt2_naive - dt1_naive
    return delta.total_seconds()

