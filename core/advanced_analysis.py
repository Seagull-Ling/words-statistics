# -*- coding: utf-8 -*-
import numpy as np
from typing import Dict, List, Tuple, Any, Optional


class PolynomialRegression:
    """
    多项式回归预测模型
    """
    
    def __init__(self, degree: int = 2):
        self.degree = degree
        self.coefficients = None
        
    def fit(self, x: np.ndarray, y: np.ndarray):
        x = np.array(x, dtype=np.float64)
        y = np.array(y, dtype=np.float64)
        
        self.coefficients = np.polyfit(x, y, self.degree)
        return self
    
    def predict(self, x: np.ndarray) -> np.ndarray:
        if self.coefficients is None:
            raise ValueError("Model not fitted yet")
        x = np.array(x, dtype=np.float64)
        return np.polyval(self.coefficients, x)
    
    def get_equation(self) -> str:
        if self.coefficients is None:
            return "Model not fitted"
        
        terms = []
        for i, coef in enumerate(self.coefficients):
            power = len(self.coefficients) - i - 1
            if abs(coef) < 1e-10:
                continue
            
            coef_str = f"{coef:.4f}"
            if power == 0:
                terms.append(coef_str)
            elif power == 1:
                terms.append(f"{coef_str}x")
            else:
                terms.append(f"{coef_str}x^{power}")
        
        return "y = " + " + ".join(terms)


class ExponentialSmoothing:
    """
    指数平滑模型 (Holt's method for trend)
    """
    
    def __init__(self, alpha: float = 0.3, beta: float = 0.1):
        self.alpha = alpha
        self.beta = beta
        self.level = None
        self.trend = None
        self.history = None
        
    def fit(self, y: np.ndarray):
        y = np.array(y, dtype=np.float64)
        n = len(y)
        
        self.level = np.zeros(n)
        self.trend = np.zeros(n)
        self.history = y
        
        self.level[0] = y[0]
        self.trend[0] = y[1] - y[0] if n > 1 else 0
        
        for i in range(1, n):
            self.level[i] = self.alpha * y[i] + (1 - self.alpha) * (self.level[i-1] + self.trend[i-1])
            self.trend[i] = self.beta * (self.level[i] - self.level[i-1]) + (1 - self.beta) * self.trend[i-1]
        
        return self
    
    def predict(self, steps: int = 1) -> np.ndarray:
        if self.level is None or self.trend is None:
            raise ValueError("Model not fitted yet")
        
        last_level = self.level[-1]
        last_trend = self.trend[-1]
        
        predictions = []
        for h in range(1, steps + 1):
            pred = last_level + h * last_trend
            predictions.append(pred)
        
        return np.array(predictions)
    
    def get_fitted_values(self) -> np.ndarray:
        if self.level is None or self.trend is None:
            raise ValueError("Model not fitted yet")
        
        fitted = []
        for i in range(len(self.level)):
            if i == 0:
                fitted.append(self.level[0])
            else:
                fitted.append(self.level[i-1] + self.trend[i-1])
        
        return np.array(fitted)


class MovingAverage:
    """
    移动平均模型
    """
    
    def __init__(self, window: int = 3):
        self.window = window
        
    def fit_predict(self, y: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        y = np.array(y, dtype=np.float64)
        n = len(y)
        
        fitted = np.zeros(n)
        for i in range(n):
            start = max(0, i - self.window + 1)
            end = i + 1
            fitted[i] = np.mean(y[start:end])
        
        next_pred = np.mean(y[-self.window:])
        return fitted, np.array([next_pred])


def analyze_trend(x: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
    """
    分析趋势
    """
    x = np.array(x, dtype=np.float64)
    y = np.array(y, dtype=np.float64)
    
    n = len(x)
    if n < 2:
        return {"error": "Not enough data points"}
    
    slope, intercept = np.polyfit(x, y, 1)
    
    y_pred = slope * x + intercept
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0
    
    if slope > 0.01:
        trend = "上升"
    elif slope < -0.01:
        trend = "下降"
    else:
        trend = "平稳"
    
    return {
        "trend": trend,
        "slope": float(slope),
        "intercept": float(intercept),
        "r_squared": float(r_squared),
        "linear_equation": f"y = {slope:.4f}x + {intercept:.4f}"
    }


def predict_with_models(x: np.ndarray, y: np.ndarray, 
                        predict_years: List[int],
                        poly_degree: int = 2) -> Dict[str, Any]:
    """
    使用多种模型进行预测
    """
    x = np.array(x, dtype=np.float64)
    y = np.array(y, dtype=np.float64)
    predict_years = np.array(predict_years, dtype=np.float64)
    
    results = {}
    
    try:
        poly_model = PolynomialRegression(degree=poly_degree)
        poly_model.fit(x, y)
        poly_predictions = poly_model.predict(predict_years)
        poly_fitted = poly_model.predict(x)
        
        results["polynomial"] = {
            "name": f"{poly_degree}次多项式回归",
            "equation": poly_model.get_equation(),
            "fitted_values": poly_fitted.tolist(),
            "predictions": poly_predictions.tolist(),
            "predict_years": predict_years.tolist()
        }
    except Exception as e:
        results["polynomial"] = {"error": str(e)}
    
    try:
        es_model = ExponentialSmoothing(alpha=0.3, beta=0.1)
        es_model.fit(y)
        steps = len(predict_years)
        es_predictions = es_model.predict(steps)
        es_fitted = es_model.get_fitted_values()
        
        results["exponential_smoothing"] = {
            "name": "指数平滑模型 (Holt方法)",
            "fitted_values": es_fitted.tolist(),
            "predictions": es_predictions.tolist(),
            "predict_years": predict_years.tolist(),
            "alpha": 0.3,
            "beta": 0.1
        }
    except Exception as e:
        results["exponential_smoothing"] = {"error": str(e)}
    
    try:
        ma_model = MovingAverage(window=5)
        ma_fitted, ma_next = ma_model.fit_predict(y)
        
        ma_predictions = []
        for i in range(len(predict_years)):
            if i == 0:
                ma_predictions.append(float(ma_next[0]))
            else:
                recent_values = list(y[-4 + i:]) + ma_predictions[:i]
                if len(recent_values) >= 5:
                    ma_predictions.append(np.mean(recent_values[-5:]))
                else:
                    ma_predictions.append(np.mean(recent_values))
        
        results["moving_average"] = {
            "name": "移动平均模型 (窗口=5)",
            "fitted_values": ma_fitted.tolist(),
            "predictions": ma_predictions,
            "predict_years": predict_years.tolist(),
            "window": 5
        }
    except Exception as e:
        results["moving_average"] = {"error": str(e)}
    
    try:
        trend_analysis = analyze_trend(x, y)
        linear_predictions = trend_analysis["slope"] * predict_years + trend_analysis["intercept"]
        
        results["linear"] = {
            "name": "线性回归",
            "equation": trend_analysis["linear_equation"],
            "trend": trend_analysis["trend"],
            "r_squared": trend_analysis["r_squared"],
            "fitted_values": (trend_analysis["slope"] * x + trend_analysis["intercept"]).tolist(),
            "predictions": linear_predictions.tolist(),
            "predict_years": predict_years.tolist()
        }
    except Exception as e:
        results["linear"] = {"error": str(e)}
    
    return results


def analyze_frequency_distribution(word_freq: Dict[str, int], bins: int = 10) -> Dict[str, Any]:
    """
    分析词汇出现频率分布
    """
    frequencies = np.array(list(word_freq.values()))
    
    if len(frequencies) == 0:
        return {"error": "No frequency data"}
    
    hist, bin_edges = np.histogram(frequencies, bins=bins)
    
    mean_freq = np.mean(frequencies)
    median_freq = np.median(frequencies)
    std_freq = np.std(frequencies)
    max_freq = np.max(frequencies)
    min_freq = np.min(frequencies)
    
    total_words = len(word_freq)
    once_words = sum(1 for f in frequencies if f == 1)
    rare_words = sum(1 for f in frequencies if f <= 2)
    common_words = sum(1 for f in frequencies if f >= 10)
    
    return {
        "histogram": {
            "counts": hist.tolist(),
            "bin_edges": bin_edges.tolist()
        },
        "statistics": {
            "mean": float(mean_freq),
            "median": float(median_freq),
            "std": float(std_freq),
            "max": int(max_freq),
            "min": int(min_freq),
            "total_words": total_words,
            "once_words": once_words,
            "rare_words": rare_words,
            "common_words": common_words,
            "once_ratio": once_words / total_words if total_words > 0 else 0,
            "rare_ratio": rare_words / total_words if total_words > 0 else 0,
            "common_ratio": common_words / total_words if total_words > 0 else 0
        }
    }
