# Question 2 - Price Elasticity Analysis by Model

## Objective
This analysis aims to identify which BMW models are most sensitive to price changes and how price elasticity varies under different GDP growth conditions.

## Dataset
The dataset contains BMW global sales data from 2018 to 2025, including:
- Model
- Avg_Price_EUR
- Units_Sold
- GDP_Growth
- Region and time dimensions

## Methodology
1. Grouped the dataset by **Model**
2. Used the correlation between **Avg_Price_EUR** and **Units_Sold** as a simple proxy for price elasticity
3. Interpreted:
   - Negative correlation = higher price sensitivity
   - Positive or near-zero correlation = lower price sensitivity
4. Split the dataset into **High GDP** and **Low GDP** groups using the median GDP_Growth
5. Compared elasticity patterns across economic conditions

## Key Findings
- Electric vehicles such as **iX** and some premium sedans such as **5 Series** show higher price sensitivity
- Models such as **X5** and **X7** show relatively low sensitivity to price changes
- Price sensitivity tends to be stronger in high GDP environments for some models
- The results suggest that pricing strategy should vary by both model type and macroeconomic condition

## Output
The script prints:
- Most price-sensitive models
- Least price-sensitive models
- Elasticity comparison under High GDP vs Low GDP conditions

## How to Run
From the project root:

```bash
python question2/solution.py