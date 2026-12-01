# -*- coding: UTF-8 -*-
from __future__ import print_function
"""
Channel List Manager - Enigma2 Plugin
A comprehensive channel list and bouquet management system
Supports Python 2.7 and Python 3.x
Compatible with OpenATV, OpenPLI, OpenVision, BlackHole, OpenSPA, OpenHDF, Egami, PurE2 and other Enigma2 images
"""

__version__ = "2.0.0"
__author__ = "Channel List Manager Team"
__license__ = "GPLv3"

# Plugin metadata
PLUGIN_ID = "ChannelListManager"
PLUGIN_VERSION = "2.0.0"
PLUGIN_NAME = "Channel List Manager"
PLUGIN_DESC = "Download, manage and update channel lists and bouquets"
PLUGIN_AUTHOR = "Channel List Manager Team"

# Compatibility layer
import sys

def get_python_version():
	"""Return the major Python version (2 or 3)"""
	return sys.version_info[0]

def is_python3():
	"""Check if running on Python 3"""
	return sys.version_info[0] >= 3

# Unicode handling for Python 2/3 compatibility
if is_python3():
	def to_unicode(s):
		if s is None:
			return u""
		if isinstance(s, bytes):
			try:
				return s.decode('utf-8')
			except:
				return str(s)
		return str(s)
else:
	def to_unicode(s):
		if s is None:
			return u""
		if isinstance(s, str):
			try:
				return s.decode('utf-8')
			except:
				return s
		return s

# Print function for Python 2 compatibility
if is_python3():
	def py_print(*args, **kwargs):
		print(*args, **kwargs)
else:
	def py_print(*args, **kwargs):
		print(*args)

print = py_print

print("[ChannelListManager] Plugin initialized - Version: {}".format(PLUGIN_VERSION))
