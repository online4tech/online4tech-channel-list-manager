# -*- coding: UTF-8 -*-
from __future__ import print_function
"""
Compatibility Layer - Python 2/3 and Image Compatibility
"""

import sys
import os

# Python version detection
def get_python_version():
	"""Return the major Python version (2 or 3)"""
	return sys.version_info[0]

def is_python3():
	"""Check if running on Python 3"""
	return sys.version_info[0] >= 3

def is_python2():
	"""Check if running on Python 2"""
	return sys.version_info[0] == 2

# String handling for Python 2/3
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
	
	def to_bytes(s):
		if s is None:
			return b""
		if isinstance(s, bytes):
			return s
		if isinstance(s, str):
			return s.encode('utf-8')
		return to_bytes(str(s))
	
	def u(s):
		"""Unicode string helper"""
		if isinstance(s, bytes):
			return s.decode('utf-8')
		return s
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
	
	def to_bytes(s):
		if s is None:
			return b""
		if isinstance(s, str):
			try:
				return s.encode('utf-8')
			except:
				return s
		return str(s).encode('utf-8')
	
	def u(s):
		"""Unicode string helper"""
		if isinstance(s, str):
			try:
				return s.decode('utf-8')
			except:
				return s
		return s

# Print function for Python 2 compatibility
if is_python3():
	def p_print(*args, **kwargs):
		print(*args, **kwargs)
else:
	def p_print(*args, **kwargs):
		print(*args)

# Dictionary items view for Python 2
if is_python3():
	def dict_items(d):
		return d.items()
else:
	def dict_items(d):
		return d.iteritems()

# Dictionary keys view for Python 2
if is_python3():
	def dict_keys(d):
		return d.keys()
else:
	def dict_keys(d):
		return d.iterkeys()

# Dictionary values view for Python 2
if is_python3():
	def dict_values(d):
		return d.values()
else:
	def dict_values(d):
		return d.itervalues()

# URL handling for Python 2/3
if is_python3():
	import urllib.request as urllib2
	import urllib.error
	class HTTPError(urllib.error.HTTPError):
		pass
	class URLError(urllib.error.URLError):
		pass
else:
	import urllib2
	class HTTPError(Exception):
		pass
	class URLError(Exception):
		pass

# Import ImageHandler for image-specific code
def get_image_type():
	"""Detect the Enigma2 image type"""
	try:
		from Components.SystemInfo import SystemInfo
		
		if SystemInfo.get("IsOpenPLI", False):
			return "openpli"
		if SystemInfo.get("IsOpenATV", False):
			return "openatv"
		if SystemInfo.get("IsOpenVision", False):
			return "openvision"
		if SystemInfo.get("IsBlackHole", False):
			return "blackhole"
		if SystemInfo.get("IsOpenSPA", False):
			return "openspa"
		if SystemInfo.get("IsOpenHDF", False):
			return "openhdf"
		if SystemInfo.get("IsEgami", False):
			return "egami"
		if SystemInfo.get("IsPure2", False):
			return "pure2"
		if SystemInfo.get("IsMerlin", False):
			return "merlin"
		
		# Check for fallback detection
		try:
			with open("/etc/enigma2/postprocessing.sh", "r") as f:
				content = to_unicode(f.read())
				if "openpli" in content.lower():
					return "openpli"
		except:
			pass
		
		return "unknown"
	except Exception as e:
		print("[Compatibility] Error detecting image type: {}".format(str(e)))
		return "unknown"

def get_screen_resolution():
	"""Get screen resolution"""
	try:
		from enigma import getDesktop
		desktop = getDesktop(0)
		if desktop:
			Resolutions = (720, 576), (1024, 576), (1280, 720), (1920, 1080)
			screen_size = desktop.size()
			for res in Resolutions:
				if res[0] <= 1920 and res[1] <= 1080:
					if screen_size.width() >= res[0] * 0.9 and screen_size.height() >= res[1] * 0.9:
						return "HD" if res[0] < 1920 else "FHD"
			return "HD"
	except:
		pass
	return "HD"

def is_hd_compatible():
	"""Check if HD skin should be used"""
	return get_screen_resolution() in ["HD"]

def is_fhd_compatible():
	"""Check if FHD skin should be used"""
	return get_screen_resolution() == "FHD"

def load_compatible_module(module_name, fallbacks=None):
	"""Load module with fallbacks for compatibility"""
	try:
		__import__(module_name)
		return True
	except ImportError:
		if fallbacks:
			for fallback in fallbacks:
				try:
					__import__(fallback)
					return True
				except ImportError:
					continue
		return False

def safe_open(path, mode='r', encoding='utf-8'):
	"""Safe file open with Python 2/3 compatibility"""
	if is_python3():
		return open(path, mode, encoding=encoding if 'b' not in mode else None)
	else:
		if 'b' in mode:
			return open(path, mode)
		return open(path, mode)

def safe_remove(path):
	"""Safely remove a file"""
	try:
		if os.path.exists(path):
			os.remove(path)
			return True
	except Exception as e:
		print("[Compatibility] Error removing file {}: {}".format(path, str(e)))
		return False

def safe_rmtree(path):
	"""Safely remove a directory tree"""
	try:
		if os.path.exists(path):
			import shutil
			shutil.rmtree(path)
			return True
	except Exception as e:
		print("[Compatibility] Error removing directory {}: {}".format(path, str(e)))
		return False
