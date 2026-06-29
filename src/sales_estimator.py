"""
Sales Metrics Estimator
Provides data-driven sales estimates based on actual property data and locality statistics
"""
import pandas as pd
import numpy as np
from typing import Dict, Tuple, Optional


class SalesEstimator:
    """
    Estimates sales metrics based on actual locality data and demand scores.
    Returns realistic ranges instead of point estimates.
    """
    
    def __init__(self, predictions_df: Optional[pd.DataFrame] = None):
        """
        Initialize the estimator with property predictions data
        
        Args:
            predictions_df: DataFrame with property predictions (optional, can load later)
        """
        self.predictions_df = predictions_df
        self.locality_stats = {}
        
        if predictions_df is not None and not predictions_df.empty:
            self._calculate_locality_stats()
    
    def _calculate_locality_stats(self):
        """Calculate statistical profiles for each locality"""
        if self.predictions_df is None or self.predictions_df.empty:
            return
        
        for locality in self.predictions_df['area'].unique():
            loc_data = self.predictions_df[self.predictions_df['area'] == locality]
            
            # Try to find demand score column (may have different names)
            demand_col = None
            for col in ['predicted_demand_score', 'demand_score', 'predicted_demand']:
                if col in loc_data.columns:
                    demand_col = col
                    break
            
            if demand_col is None:
                continue
            
            demand_scores = loc_data[demand_col]
            
            self.locality_stats[locality] = {
                'mean_demand': demand_scores.mean(),
                'std_demand': demand_scores.std(),
                'median_demand': demand_scores.median(),
                'percentile_25': demand_scores.quantile(0.25),
                'percentile_75': demand_scores.quantile(0.75),
                'total_properties': len(loc_data),
                'avg_price': loc_data['price'].mean() if 'price' in loc_data.columns else None,
                'avg_age': loc_data['property_age'].mean() if 'property_age' in loc_data.columns else 5
            }
    
    def estimate_sale_probability(self, demand_score: float, locality: str) -> Tuple[int, int]:
        """
        Estimate sale probability range based on demand score relative to locality
        
        Args:
            demand_score: Predicted demand score (0-100)
            locality: Locality name
            
        Returns:
            Tuple of (min_probability, max_probability) in percentage
        """
        stats = self.locality_stats.get(locality, {})
        
        if not stats:
            # Fallback to general ranges if no locality data
            if demand_score >= 75:
                return (65, 85)
            elif demand_score >= 60:
                return (50, 70)
            elif demand_score >= 40:
                return (30, 50)
            else:
                return (15, 35)
        
        # Calculate position relative to locality distribution
        mean = stats['mean_demand']
        std = stats['std_demand']
        
        if demand_score > mean + std:
            # Above average + 1 std dev
            return (70, 90)
        elif demand_score > mean:
            # Above average
            return (55, 75)
        elif demand_score > mean - std:
            # Below average but within 1 std dev
            return (35, 55)
        else:
            # Below average - 1 std dev
            return (20, 40)
    
    def estimate_time_to_sell(self, demand_score: float, locality: str, 
                             property_age: int = 0) -> Tuple[int, int]:
        """
        Estimate time to sell range in days
        
        Args:
            demand_score: Predicted demand score (0-100)
            locality: Locality name
            property_age: Age of property in years
            
        Returns:
            Tuple of (min_days, max_days)
        """
        stats = self.locality_stats.get(locality, {})
        
        # Base time estimates based on demand score
        if demand_score >= 75:
            base_min, base_max = 30, 60
        elif demand_score >= 60:
            base_min, base_max = 60, 120
        elif demand_score >= 40:
            base_min, base_max = 90, 180
        else:
            base_min, base_max = 120, 240
        
        # Adjust for property age (older properties take longer)
        age_adjustment = min(property_age * 2, 30)  # Cap at 30 days
        
        # Adjust based on locality stats if available
        locality_adjustment = 0
        if stats and stats.get('mean_demand'):
            mean = stats['mean_demand']
            if demand_score > mean:
                # Better than average = faster
                locality_adjustment = -10
            elif demand_score < mean - 10:
                # Worse than average = slower
                locality_adjustment = 15
        
        final_min = max(15, base_min + age_adjustment + locality_adjustment)
        final_max = min(365, base_max + age_adjustment + locality_adjustment)
        
        return (int(final_min), int(final_max))
    
    def estimate_liquidity_score(self, demand_score: float, locality: str, 
                                 has_garage: bool = False, 
                                 property_age: int = 0) -> Tuple[int, int]:
        """
        Estimate liquidity score range (how easily the property can be sold)
        
        Args:
            demand_score: Predicted demand score (0-100)
            locality: Locality name
            has_garage: Whether property has garage
            property_age: Age of property in years
            
        Returns:
            Tuple of (min_score, max_score) out of 100
        """
        # Start with demand score as base
        base_score = demand_score
        
        # Adjust for property features
        garage_bonus = 5 if has_garage else 0
        age_penalty = min(property_age * 0.5, 10)  # Cap at 10 points
        
        # Calculate range with some variance
        adjusted_score = base_score + garage_bonus - age_penalty
        
        min_score = max(0, int(adjusted_score - 8))
        max_score = min(100, int(adjusted_score + 8))
        
        return (min_score, max_score)
    
    def estimate_infrastructure_risk(self, locality: str, 
                                    infra_satisfaction: float = 0,
                                    property_age: int = 0) -> Tuple[int, int]:
        """
        Estimate infrastructure risk range
        
        Args:
            locality: Locality name
            infra_satisfaction: Infrastructure satisfaction score (-1 to 1)
            property_age: Age of property in years
            
        Returns:
            Tuple of (min_risk, max_risk) out of 100 (higher = more risk)
        """
        # Base risk calculation (inverse of satisfaction)
        # Convert from [-1, 1] to [0, 100] risk scale
        base_risk = 50 - (infra_satisfaction * 30)  # Range: 20-80
        
        # Small adjustment for property age
        age_adjustment = min(property_age * 0.2, 5)
        
        adjusted_risk = base_risk + age_adjustment
        
        min_risk = max(0, int(adjusted_risk - 8))
        max_risk = min(100, int(adjusted_risk + 8))
        
        return (min_risk, max_risk)
    
    def get_all_estimates(self, demand_score: float, locality: str,
                         infra_satisfaction: float = 0,
                         has_garage: bool = False,
                         property_age: int = 0) -> Dict[str, Tuple[int, int]]:
        """
        Get all sales metric estimates at once
        
        Args:
            demand_score: Predicted demand score (0-100)
            locality: Locality name
            infra_satisfaction: Infrastructure satisfaction score (-1 to 1)
            has_garage: Whether property has garage
            property_age: Age of property in years
            
        Returns:
            Dictionary with all metric ranges
        """
        return {
            'sale_probability': self.estimate_sale_probability(demand_score, locality),
            'time_to_sell': self.estimate_time_to_sell(demand_score, locality, property_age),
            'liquidity_score': self.estimate_liquidity_score(demand_score, locality, 
                                                            has_garage, property_age),
            'infrastructure_risk': self.estimate_infrastructure_risk(locality, 
                                                                     infra_satisfaction, 
                                                                     property_age)
        }
    
    def format_range(self, min_val: int, max_val: int, 
                    metric_type: str = 'percentage') -> str:
        """
        Format a range for display
        
        Args:
            min_val: Minimum value
            max_val: Maximum value
            metric_type: Type of metric ('percentage', 'days', 'score')
            
        Returns:
            Formatted string
        """
        if metric_type == 'percentage':
            return f"{min_val}-{max_val}%"
        elif metric_type == 'days':
            return f"{min_val}-{max_val} days"
        else:  # score
            return f"{min_val}-{max_val}/100"
