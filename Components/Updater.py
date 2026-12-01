# -*- coding: UTF-8 -*-
from __future__ import print_function
"""
Updater Module - Check for and apply updates
"""

import os
import sys
import json
import time
from datetime import datetime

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

try:
	from Components.Logger import log_info, log_error, log_debug
except ImportError:
	def log_info(msg): print("[INFO] {}".format(to_unicode(msg)))
	def log_error(msg): print("[ERROR] {}".format(to_unicode(msg)))
	def log_debug(msg): print("[DEBUG] {}".format(to_unicode(msg)))

try:
	from Components.Downloader import DownloadManager
except ImportError:
	class DownloadManager:
		def download(self, *args, **kwargs):
			return {'success': False, 'message': 'Downloader not available', 'size': 0}

# Plugin version constant
PLUGIN_VERSION = "2.0.0"
PLUGIN_UPDATE_URL = "https://raw.githubusercontent.com/emilnabil/channel-list-manager-updates/main/version.json"

class UpdateChecker:
	"""Check and manage plugin updates"""
	
	def __init__(self, update_url=None):
		"""
		Initialize update checker
		
		Args:
			update_url: URL to version.json file
		"""
		self.update_url = update_url or PLUGIN_UPDATE_URL
		self.current_version = PLUGIN_VERSION
		self.cache_file = "/tmp/.channellist_update_cache"
		self.cache_timeout = 86400  # 24 hours
	
	def check_for_update(self):
		"""
		Check if update is available
		
		Returns:
			dict: {'update_available': bool, 'version': str, 'message': str, 'changes': str, 'download_url': str}
		"""
		result = {
			'update_available': False,
			'version': self.current_version,
			'message': 'No update available',
			'changes': '',
			'download_url': '',
			'latest_version': None
		}
		
		try:
			# Check cache first
			if self._is_cache_valid():
				cached = self._load_cache()
				if cached:
					result.update(cached)
					self._compare_versions(cached.get('version', ''), result)
					return result
			
			# Download version info
			dm = DownloadManager()
			download_result = dm.download(self.update_url, "/tmp/version_check.json")
			
			if not download_result.get('success'):
				log_debug("Update check failed: {}".format(download_result.get('message', 'Unknown error')))
				return result
			
			# Read version data
			version_file = "/tmp/version_check.json"
			if os.path.exists(version_file):
				with open(version_file, 'r') as f:
					content = f.read()
					if is_python3() and isinstance(content, bytes):
						content = content.decode('utf-8')
					try:
						data = json.loads(to_unicode(content)) if not is_python3() else json.loads(content)
						latest_version = data.get('version', '')
						changes = data.get('changes', '')
						download_url = data.get('download_url', '')
						release_date = data.get('release_date', '')
						
						result['latest_version'] = latest_version
						result['version'] = latest_version
						result['download_url'] = download_url
						result['changes'] = changes
						result['release_date'] = release_date
						
						# Compare versions
						self._compare_versions(latest_version, result)
						
						# Cache the result
						self._cache_result(result)
						
					except Exception as e:
						log_error("Failed to parse version data: {}".format(str(e)))
			
			# Clean up
			try:
				if os.path.exists(version_file):
					os.remove(version_file)
			except:
				pass
			
		except Exception as e:
			log_error("Update check error: {}".format(str(e)))
		
		return result
	
	def _is_cache_valid(self):
		"""Check if cache is still valid"""
		try:
			if not os.path.exists(self.cache_file):
				return False
			
			cache_age = time.time() - os.path.getmtime(self.cache_file)
			return cache_age < self.cache_timeout
		except:
			return False
	
	def _load_cache(self):
		"""Load cached update info"""
		try:
			with open(self.cache_file, 'r') as f:
				content = to_unicode(f.read()) if not is_python3() else f.read()
				if content:
					try:
						return json.loads(content)
					except:
						pass
		except:
			pass
		return None
	
	def _cache_result(self, result):
		"""Cache update result"""
		try:
			with open(self.cache_file, 'w') as f:
				if is_python3():
					f.write(json.dumps(result, ensure_ascii=False))
				else:
					f.write(json.dumps(result, ensure_ascii=False))
		except:
			pass
	
	def _compare_versions(self, latest, result):
		"""Compare versions and set update_available flag"""
		if self._is_newer_version(latest, self.current_version):
			result['update_available'] = True
			result['message'] = "New version available: {}".format(latest)
		else:
			result['update_available'] = False
			result['message'] = "You are running the latest version"
	
	def _is_newer_version(self, latest, current):
		"""Compare version strings"""
		try:
			def parse_version(v):
				parts = []
				for part in v.split('.'):
					try:
						parts.append(int(part))
					except:
						# Handle versions like "2.0.0-beta1"
						clean = ''
						for c in part:
							if c.isdigit():
								clean += c
							else:
								break
						if clean:
							parts.append(int(clean))
				return parts
			
			latest_parts = parse_version(latest)
			current_parts = parse_version(current)
			
			# Pad with zeros
			max_len = max(len(latest_parts), len(current_parts))
			latest_parts.extend([0] * (max_len - len(latest_parts)))
			current_parts.extend([0] * (max_len - len(current_parts)))
			
			return latest_parts > current_parts
		except:
			return False
	
	def download_update(self, download_url, dest_path, progress_callback=None):
		"""
		Download update file
		
		Args:
			download_url: URL to download from
			dest_path: Destination path
			progress_callback: Optional progress callback
		
		Returns:
			dict: Download result
		"""
		dm = DownloadManager()
		return dm.download(download_url, dest_path, callback=progress_callback)

class PluginUpdater:
	"""Handle plugin update installation"""
	
	def __init__(self, update_checker=None):
		self.checker = update_checker or UpdateChecker()
	
	def update_available(self):
		"""Check if update is available"""
		result = self.checker.check_for_update()
		return result.get('update_available', False)
	
	def perform_update(self, download_path, install_callback=None):
		"""
		Perform plugin update
		
		Args:
			download_path: Path to downloaded update
			install_callback: Optional callback for installation progress
		
		Returns:
			dict: Result with success status
		"""
		try:
			if not os.path.exists(download_path):
				return {'success': False, 'message': 'Update file not found'}
			
			# In a real implementation, this would:
			# 1. Extract the IPK package
			# 2. Stop Enigma2
			# 3. Replace files
			# 4. Restart Enigma2
			
			log_info("Update installation would be performed here")
			return {'success': True, 'message': 'Update would be installed'}
		
		except Exception as e:
			log_error("Update installation failed: {}".format(str(e)))
			return {'success': False, 'message': str(e)}
