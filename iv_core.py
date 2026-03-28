import math

def calculate_expected_move(straddle_cost, current_price):
    """根据 ATM 跨式成本计算预期波动百分比和绝对值"""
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
        return round(val / tick) * tick

    setups = {}
    for name, multiplier in [('铁壁阵 (A)', 1.6), ('均衡阵 (B)', 1.3), ('搏杀阵 (C)', 1.0)]:
        offset = em_abs * multiplier
        sell_put = round_strike(current_price - offset)
        buy_put = round_strike(sell_put - 5)
        sell_call = round_strike(current_price + offset)
        buy_call = round_strike(sell_call + 5)
        
        if sell_put <= 0: sell_put = 1.0
        if buy_put <= 0: buy_put = 0.5
        
        setups[name] = {
            'sell_put': sell_put,
            'buy_put': buy_put,
            'sell_call': sell_call,
            'buy_call': buy_call,
            'stop_loss': '浮亏达权利金的 50% 无条件平仓'
        }
    return setups

def calculate_pnl_metrics(current_price, buy_call, sell_call, sell_put, buy_put):
    """
    计算铁鹰策略的财务指标:
    - 净权利金 (假设中间卖出腿收入约为行权价差的 60%)
    - 保证金占用
    - 最大亏损
    - ROI
    """
    # 简化估算：卖出腿收入 - 买入腿支出 = 净权利金
    # 假设 ATM 期权价格约为 EM 的 40%, OTV 递减
    call_width = buy_call - sell_call
    put_width = sell_put - buy_put
    
    # 估算权利金 (基于经验公式)
    sell_call_premium = (current_price * 0.03) * (sell_call / current_price - 1) ** -2 if sell_call > current_price else current_price * 0.05
    sell_put_premium = (current_price * 0.03) * (1 - sell_put / current_price) ** -2 if sell_put < current_price else current_price * 0.05
    buy_call_premium = sell_call_premium * 0.5
    buy_put_premium = sell_put_premium * 0.5
    
    net_premium = (sell_call_premium + sell_put_premium) - (buy_call_premium + buy_put_premium)
    if net_premium <= 0: net_premium = call_width * 0.3  # fallback
    
    # 保证金 = 行权价宽度 - 净权利金
    margin_required = max(call_width, put_width) - net_premium
    
    # 最大亏损 = 行权价宽度 - 净权利金
    max_loss = max(call_width, put_width) - net_premium
    
    # 止损金额 (50% 权利金亏损)
    stop_loss_amount = net_premium * 0.5
    
    # ROI
    roi = (net_premium / margin_required) * 100 if margin_required > 0 else 0
    
    return {
        'net_premium': net_premium,
        'margin_required': margin_required,
        'max_loss': max_loss,
        'stop_loss_amount': stop_loss_amount,
        'roi': roi
    }
