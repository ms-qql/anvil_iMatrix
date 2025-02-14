from ._anvil_designer import HomepageTemplate
from anvil import *
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import anvil.media
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import time
import json

# Drop-down lists based on datatable entries
day_list = ['1','2','3','4','5','6','7','8','9','10','11','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26','27','28','29','30','31']
month_list = ['1','2','3','4','5','6','7','8','9','10','11','12'] 
year_list_start = ['2023','2024']
year_list_end = ['2023','2024','2025','2026']
asset_list = ['BTC','ETH','SOL']
strategy_list = ['VD']
tf_list = ['5Min','10Min','15Min','30Min','45Min','1H']
# user_list = [(user['user']) for user in app_tables.user_invests.search()]

class Homepage(HomepageTemplate):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)
    # date selection
    self.start_day_drop_down.items = day_list    
    self.start_month_drop_down.items = month_list
    self.start_year_drop_down.items = year_list_start
    self.end_day_drop_down.items = day_list     
    self.end_month_drop_down.items = month_list
    self.end_year_drop_down.items = year_list_end    
    self.asset_drop_down.items = asset_list  
    self.strategy_drop_down.items = strategy_list   
    self.timeframe_drop_down.items = tf_list        
    #anvil.server.call('create_tables') # Only needed, if there are new tables      


  # -------------- Own support functions ----------------------------------  
  
  def convert_to_date(self, month, year):
    return datetime(int(year), int(month), 1)
  
  def convert_to_date_world(self, day, month, year):
    if int(day) < 10:
      day_str = '0' + day
    else:
      day_str = day
    if int(month) < 10:
      month_str = '0' + month
    else:
      month_str = month
    date_world = year + '-' + month_str + '-' + day_str
    print('Chosen date: ', date_world)
    return date_world
  
  def get_start_date(self):
    # Initial values for drop-down menu
    year_selected = '2024' 
    month_selected = '3' 
    day_selected = '1'     
    # Update values in case new field in drop-down is selected
    if self.start_day_drop_down.selected_value:
      day_selected = self.start_day_drop_down.selected_value
    if self.start_month_drop_down.selected_value:
      month_selected = self.start_month_drop_down.selected_value
    if self.start_year_drop_down.selected_value:
      year_selected = self.start_year_drop_down.selected_value
    return self.convert_to_date_world(day_selected, month_selected, year_selected)

  def get_end_date(self):
    # Initial values for drop-down menu
    year_selected = '2026' 
    month_selected = '1' 
    day_selected = '1'     
    # Update values in case new field in drop-down is selected
    if self.end_day_drop_down.selected_value:
      day_selected = self.end_day_drop_down.selected_value
    if self.end_month_drop_down.selected_value:
      month_selected = self.end_month_drop_down.selected_value
    if self.end_year_drop_down.selected_value:
      year_selected = self.end_year_drop_down.selected_value
    return self.convert_to_date_world(day_selected, month_selected, year_selected)  

  def get_asset(self):
    # Initial values for drop-down menu
    asset_selected = 'btc'   
    # Update values in case new field in drop-down is selected
    if self.asset_drop_down.selected_value:
      asset_selected = self.asset_drop_down.selected_value
    return asset_selected.lower()  
  
  def get_strategy(self):
    # Initial values for drop-down menu
    strategy_selected = 'VD'   
    # Update values in case new field in drop-down is selected
    if self.strategy_drop_down.selected_value:
      strategy_selected = self.strategy_drop_down.selected_value
    return strategy_selected  

  def get_timeframe(self):
    # Initial values for drop-down menu
    tf_selected = '30Min'   
    # Update values in case new field in drop-down is selected
    if self.timeframe_drop_down.selected_value:
      tf_selected = self.timeframe_drop_down.selected_value
    return tf_selected    

  
  # -------------- Own functions ----------------------------------  
   
  def update_graphs_button_click(self, **event_args):
    """This method is called when the button is clicked"""  
    start_date_selected = self.get_start_date()
    end_date_selected = self.get_end_date()    
    asset_selected = self.get_asset()   
    strategy_selected = self.get_strategy()         
    autodate_checked = self.autodate_check_box.checked  
    filt_extremes_checked = self.filter_double_extremes_check_box.checked
    tf_selected = self.get_timeframe()   

    min_peak = int(self.min_peak_text_box.text)
    vert_dist = int(self.vert_dist_text_box.text)    
    peak_dist = int(self.peak_dist_text_box.text)      
    peak_width = int(self.peak_width_text_box.text)      
    peak_prominence = int(self.peak_prominence_text_box.text)  
    smooth_factor = int(self.smooth_factor_text_box.text)
    rewind = int(self.rewind_text_box.text)         
    #asset_selected = 'eth'
    #print('Autodate Checkbox: ', autodate_checked)
    calc_json = anvil.server.call('calc_all', autodate_checked, start_date_selected, end_date_selected, asset_selected, strategy_selected, tf_selected, min_peak, vert_dist, peak_dist, peak_width, peak_prominence, rewind, filt_extremes_checked, smooth_factor)
    fig_json = anvil.server.call('update_price_chart', calc_json)
    self.price_plot.figure = json.loads(fig_json) #get data from DB
    fig_json = anvil.server.call('update_strategy_chart', calc_json)
    self.strategy_plot.figure = json.loads(fig_json)

  def autoload_button_click(self, **event_args):
    """This method is called when the button is clicked"""
    #anvil.server.call('auto_import_hyblock_multi','ETH')
    anvil.server.call('auto_import_hyblock_btc')    
    #anvil.server.call('auto_import_hyblock_bot_btc')    

  def test_button_click(self, **event_args):
    """This method is called when the button is clicked"""
    #anvil.server.call('load_asset_pos') 
    anvil.server.call('auto_check_trade') #auto_check_trade, auto_load_stats')    
    
  def backtest_button_click(self, **event_args):
    """This method is called when the button is clicked"""
    start_date_selected = self.get_start_date()
    end_date_selected = self.get_end_date()   
    asset_selected = self.get_asset()   
    strategy_selected = self.get_strategy()    
    autodate_checked = self.autodate_check_box.checked   
    tf_selected = self.get_timeframe()  
    filt_extremes_checked = self.filter_double_extremes_check_box.checked    

    min_peak = int(self.min_peak_text_box.text)
    vert_dist = int(self.vert_dist_text_box.text)    
    peak_dist = int(self.peak_dist_text_box.text)      
    peak_width = int(self.peak_width_text_box.text)      
    peak_prominence = int(self.peak_prominence_text_box.text)  
    smooth_factor = int(self.smooth_factor_text_box.text)
    rewind = 0 #int(self.rewind_text_box.text)
    
    #asset_selected = 'eth'
    #tf_selected = '15Min'  
    self.backtest_equity_plot.visible = True    
    calc_json = anvil.server.call('calc_all', autodate_checked, start_date_selected, end_date_selected, asset_selected, strategy_selected, tf_selected, min_peak, vert_dist, peak_dist, peak_width, peak_prominence, rewind, filt_extremes_checked, smooth_factor)    
    df_json = anvil.server.call('save_backtest_score', calc_json)
    fig_json = anvil.server.call('perform_backtest', df_json)
    self.backtest_equity_plot.figure = json.loads(fig_json)

  def file_loader_1_change(self, file, **event_args):
    """This method is called when a new file is loaded into this FileLoader"""
    anvil.server.call('upload_hyblock_table',file, 'hyblock_btc') # Upload Data  













  










