# -*- coding: UTF-8 -*-
from __future__ import print_function
"""
Downloader Module - Handle file downloads
"""

import os
import sys
import threading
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

try:
	from Components.Logger import log_info, log_error, log_debug
except ImportError:
	def log_info(msg): print("[INFO] {}".format(to_unicode(msg)))
	def log_error(msg): print("[ERROR] {}".format(to_unicode(msg)))
	def log_debug(msg): print("[DEBUG] {}".format(to_unicode(msg)))

try:
	if is_python3():
		import urllib.request as urllib2
		import ssl
	else:
		import urllib2
except ImportError:
	urllib2 = None

class DownloadManager:
	"""Manages file downloads with progress reporting"""
	
	def __init__(self, session=None):
		self.session = session
		self.downloads = {}
		self.max_concurrent = 3
		self.active_downloads = 0
	
	def download(self, url, dest_path, show_progress=True, callback=None, error_callback=None):
		"""
		Download a file from URL
		
		Args:
			url: Source URL
			dest_path: Destination file path
			show_progress: Whether to show progress indicator
			callback: Progress callback (bytes_downloaded, total_bytes) -> None
			error_callback: Error callback (error_message) -> None
		
		Returns:
			dict: {'success': bool, 'message': str, 'size': int}
		"""
		log_info("Downloading: {} to {}".format(url, dest_path))
		
		result = {'success': False, 'message': '', 'size': 0}
		
		try:
			if urllib2 is None:
				result['message'] = "URL libraries not available"
				return result
			
			# Create SSL context (disable verification for GitHub raw URLs)
			if is_python3():
				ctx = ssl.create_default_context()
				ctx.check_hostname = False
				ctx.verify_mode = ssl.CERT_NONE
			else:
				ctx = None
			
			req = urllib2.Request(url)
			req.add_header('User-Agent', 'Mozilla/5.0 (Enigma2 ChannelListManager)')
			req.add_header('Accept', '*/*')
			
			response = urllib2.urlopen(req, timeout=60, context=ctx)
			total_size = int(response.headers.get('content-length', 0))
			
			downloaded = 0
			block_size = 8192
			
			# Ensure directory exists
			dest_dir = os.path.dirname(dest_path)
			if dest_dir and not os.path.exists(dest_dir):
				os.makedirs(dest_dir)
			
			with open(dest_path, 'wb') as f:
				while True:
					data = response.read(block_size)
					if not data:
						break
					f.write(data)
					downloaded += len(data)
					
					if callback and total_size > 0:
						try:
							progress = int((downloaded * 100) / total_size)
							callback(downloaded, total_size, progress)
						except:
							pass
			
			response.close()
			
			result['success'] = True
			result['size'] = downloaded
			result['message'] = "Download completed successfully"
			log_info("Download completed: {} bytes".format(downloaded))
			
		except Exception as e:
			error_msg = to_unicode(str(e))
			result['message'] = error_msg
			log_error("Download failed: {}".format(error_msg))
			if error_callback:
				error_callback(error_msg)
		
		return result
	
	def download_async(self, url, dest_path, callback=None, error_callback=None):
		"""
		Download asynchronously in a background thread
		
		Returns:
			str: Download ID
		"""
		download_id = "dl_{}".format(int(time.time() * 1000))
		
		def _download():
			result = self.download(url, dest_path, callback=callback, error_callback=error_callback)
			if callback:
				try:
					callback(result)
				except:
					pass
		
		thread = threading.Thread(target=_download)
		thread.daemon = True
		thread.start()
		self.downloads[download_id] = thread
		
		return download_id
	
	def cancel_download(self, download_id):
		"""Cancel an async download (note: doesn't actually stop the thread)"""
		if download_id in self.downloads:
			del self.downloads[download_id]
	
	def is_downloading(self, download_id):
		"""Check if download is in progress"""
		if download_id in self.downloads:
			return self.downloads[download_id].is_alive()
		return False

def download_file_simple(url, dest_path, timeout=30):
	"""
	Simple synchronous download function
	
	Args:
		url: Source URL
		dest_path: Destination file path
		timeout: Connection timeout in seconds
	
	Returns:
		tuple: (success: bool, message: str, size: int)
	"""
	manager = DownloadManager()
	result = manager.download(url, dest_path, timeout=timeout)
	return result['success'], result['message'], result['size']
