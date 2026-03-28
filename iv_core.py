import math

def calculate_expected_move(straddle_cost, current_price):
    """根据ATM跨式成本计算预期波动百分比和绝对值"""
    if current_price <= 0: return 0, 0
    em_abs = straddle_cost
    em_pct = em_abs / current_price
    return em_abs, em_pct

def generate_iron_condor_setups(current_price, em_abs):
    """
    生成三套铁鹰阵型:
    A (铁壁阵): 1.6x EM
    B (均衡阵): 1.3x EM
    C (搏杀阵): 1.0x EM
    """
    def round_strike(val, tick=1.0):
        # 简单取整，根据股票价格可能tick不同，这里统一用1块钱
        return round(val / tick) * tick

    setups = {}
    for name, multiplier in [('铁壁阵 (A)', 1.6), ('均衡阵 (B)', 1.3), ('搏杀阵 (C)', 1.0)]:
        offset = em_abs * multiplier
        sell_put = round_strike(current_price - offset)
        buy_put = round_strike(sell_put - 5) # 5块钱的保护翼
        sell_call = round_strike(current_price + offset)
        buy_call = round_strike(sell_call + 5)
        
        # 防止极端情况
        if sell_put <= 0: sell_put = 1.0
        if buy_put <= 0: buy_put = 0.5
        
        setups[name] = {
            'sell_put': sell_put,
            'buy_put': buy_put,
            'sell_call': sell_call,
            'buy_call': buy_call,
            'stop_loss': '浮亏达权利金的50%无条件平仓'
        }
    return setups
