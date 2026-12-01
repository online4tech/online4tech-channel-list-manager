# -*- coding: UTF-8 -*-
from __future__ import print_function
"""
Logger Module - Logging system for the plugin
"""

import os
import sys
import time

try:
	from Tools.Compatibility import is_python3, to_unicode, get_timestamp
except ImportError:
	is_python3 = lambda: sys.version_info[0] >= 3
	def to_unicode(s):
		if s is None:
			return u""
		if isinstance(s, bytes):
			return s.decode('utf-8', errors='replace')
		return str(s)
	get_timestamp = time.time

class Logger:
	"""Simple logger for Enigma2 plugin"""
	
	def __init__(self, name="ChannelListManager", log_file=None, level="INFO"):
		self.name = name
		self.log_file = log_file
		self.level = level
		self._levels = {
			'DEBUG': 0,
			'INFO': 1,
			'WARNING': 2,
			'ERROR': 3,
			'CRITICAL': 4
		}
		self._current_level = self._levels.get(level.upper(), 1)
	
	def set_level(self, level):
		"""Set logging level"""
		if level.upper() in self._levels:
			self._current_level = self._levels[level.upper()]
	
	def _get_timestamp(self):
		"""Get current timestamp string"""
		return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
	
	def _log(self, level_name, level_num, message):
		"""Internal logging method"""
		if level_num < self._current_level:
			return
		
		timestamp = self._get_timestamp()
		log_line = "[{}] {}: {}".format(timestamp, level_name, to_unicode(message))
		
		# Print to console
		print("[{}] {}".format(self.name, log_line))
		
		# Write to file if configured
		if self.log_file:
			try:
				with open(self.log_file, 'a') as f:
					f.write(log_line + "\n")
			except:
				pass
	
	def debug(self, message):
		"""Log debug message"""
		self._log("DEBUG", 0, message)
	
	def info(self, message):
		"""Log info message"""
		self._log("INFO", 1, message)
	
	def warning(self, message):
		"""Log warning message"""
		self._log("WARNING", 2, message)
	
	def error(self, message):
		"""Log error message"""
		self._log("ERROR", 3, message)
	
	def critical(self, message):
		"""Log critical message"""
		self._log("CRITICAL", 4, message)
	
	def exception(self, e):
		"""Log exception with full details"""
		import traceback
		tb = traceback.format_exc()
		self.error("Exception: {}\n{}".format(str(e), tb))

# Create default logger instance
_default_logger = None

def get_logger(name="ChannelListManager", log_file=None, level="INFO"):
	"""Get or create logger instance"""
	global _default_logger
	if _default_logger is None:
		_default_logger = Logger(name, log_file, level)
	return _default_logger

# Convenience functions
def log_debug(msg):
	get_logger().debug(msg)

def log_info(msg):
	get_logger().info(msg)

def log_warning(msg):
	get_logger().warning(msg)

def log_error(msg):
	get_logger().error(msg)

def log_critical(msg):
	get_logger().critical(msg)
