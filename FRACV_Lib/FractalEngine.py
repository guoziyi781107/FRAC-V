import numpy as np
import slicer
import vtk.util.numpy_support as vtk_np

class FractalEngine:
    def __init__(self):
        # 盒尺寸参数设置
        self.min_box_size = 2   # 最小盒尺寸（像素）
        self.r_squared_threshold = 0.95 # 建议的质量审计阈值

    def get_numpy_from_mask(self, segmentationNode, segmentID, referenceVolume):
        """将 Slicer 中的 Segment 转换为 Numpy 3D 矩阵"""
        # 获取掩码的二进制阵列 (Z, Y, X)
        mask_array = slicer.util.arrayFromSegmentBinaryLabelmap(segmentationNode, segmentID, referenceVolume)
        return mask_array

    def compute_3d_box_counting(self, binary_mask_3d):
        """
        核心算法：三维盒计数法计算 Df
        公式：Df = lim (log N(e) / log (1/e))
        """
        # 1. 寻找非零像素（肿瘤边缘/表面）的边界框以优化计算速度
        z, y, x = np.where(binary_mask_3d > 0)
        if len(z) == 0:
            return 0.0, 0.0
            
        # 裁剪矩阵至有效区域
        mask_trimmed = binary_mask_3d[z.min():z.max(), y.min():y.max(), x.min():x.max()]
        p = min(mask_trimmed.shape)
        
        # 2. 生成盒尺寸序列 (2的幂次)
        n = int(np.floor(np.log2(p)))
        scales = 2**np.arange(1, n)
        counts = []

        # 3. 盒计数过程
        for scale in scales:
            # 使用 numpy 的重塑功能实现快速网格计数
            # 将空间切分为 scale^3 的块，检查每块是否包含非零像素
            count = 0
            for i in range(0, mask_trimmed.shape[0], scale):
                for j in range(0, mask_trimmed.shape[1], scale):
                    for k in range(0, mask_trimmed.shape[2], scale):
                        if np.any(mask_trimmed[i:i+scale, j:j+scale, k:k+scale]):
                            count += 1
            counts.append(count)

        # 4. 线性回归提取 Df (log-log 平面斜率)
        x_vals = np.log(1.0 / scales)
        y_vals = np.log(counts)
        coeffs, residuals, _, _, _ = np.polyfit(x_vals, y_vals, 1, full=True)
        
        df_value = coeffs[0]
        
        # 5. 计算 R^2 用于审计存证
        ss_res = residuals[0] if len(residuals) > 0 else 0
        ss_tot = np.sum((y_vals - np.mean(y_vals))**2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

        return float(df_value), float(r_squared)

    def calculate_lacunarity(self, binary_mask_3d):
        """
        计算空隙度 (Lacunarity, Lambda)，用于描述纹理的异质性
        """
        # 简化版计算逻辑：基于质量分布的标准差/均值比
        mean_mass = np.mean(binary_mask_3d)
        std_mass = np.std(binary_mask_3d)
        lacunarity = (std_mass / (mean_mass + 1e-7))**2
        return float(lacunarity)