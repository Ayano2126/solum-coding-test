# Question 1 - BEV Share and Electrification Transition Analysis

## Objective
This analysis examines how BEV (Battery Electric Vehicle) share evolved from 2018 to 2025 and how it relates to Units_Sold and Revenue_EUR across different regions.

## Dataset
The dataset contains BMW global sales data (2018–2025), including:
- BEV_Share (electric vehicle penetration)
- Units_Sold
- Revenue_EUR
- Regional segmentation (Europe, China, USA, RestOfWorld)

## Methodology
1. Aggregated data by **Year and Region**
2. Computed:
   - **Weighted BEV_Share** (weighted by Units_Sold to avoid bias from low-volume models)
   - Total Units_Sold and Revenue_EUR
3. Measured relationships using **Pearson correlation**:
   - Calculated at **monthly level** to improve robustness
   - BEV_Share vs Units_Sold
   - BEV_Share vs Revenue_EUR
4. Defined electrification transition as:
   - **Change in BEV share (percentage points) from 2018 to 2025**

## Key Findings
- **China** shows the strongest electrification transition, with the largest increase in BEV share over time
- BEV adoption trends are **consistent across regions**, indicating a global shift toward electrification
- Correlation results suggest that:
  - In some regions, BEV growth aligns with higher sales and revenue
  - However, the relationship is not strongly linear, implying other factors (e.g., pricing, macro conditions) also influence performance

## Output
The script generates:
- `output/bev_trend.png`
- `output/bev_vs_units.png`
- `output/bev_vs_revenue.png`

## How to Run
```bash
python question1/solution.py