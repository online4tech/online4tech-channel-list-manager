# -*- coding: UTF-8 -*-
from __future__ import print_function
"""
Utilities Module - Common functions used across the plugin
"""

import os
import sys
import time
import shutil
import tarfile
import glob
import threading

# Import compatibility functions
try:
	from Tools.Compatibility import is_python3, to_unicode, safe_open, get_image_type, get_screen_resolution, p_print, safe_remove, safe_rmtree, HTTPError, URLError
except ImportError:
	is_python3 = lambda: sys.version_info[0] >= 3
	def to_unicode(s):
		if s is None:
			return u""
		if isinstance(s, bytes):
			return s.decode('utf-8', errors='replace')
		return str(s)
	safe_open = open
	def get_image_type():
		return "unknown"
	def get_screen_resolution():
		return "HD"
	def p_print(*args, **kwargs):
		print(*args)
	safe_remove = os.remove if os.path.exists else lambda x: None
	safe_rmtree = shutil.rmtree if os.path.exists else lambda x: None
	
	class HTTPError(Exception):
		pass
	class URLError(Exception):
		pass

try:
	if is_python3():
		import urllib.request as urllib2
		import urllib.parse as urlparse
	else:
		import urllib2
		import urlparse
except ImportError:
	urllib2 = None

# URL handling
def build_url(base, path):
	"""Build a full URL from base and path"""
	if is_python3():
		return urlparse.urljoin(base, path)
	else:
		return urlparse.urljoin(base, path)

def get_mime_type(filename):
	"""Get MIME type based on file extension"""
	ext = os.path.splitext(filename)[1].lower()
	mime_types = {
		'.gz': 'application/gzip',
		'.tar': 'application/x-tar',
		'.tar.gz': 'application/gzip',
		'.tgz': 'application/gzip',
		'.zip': 'application/zip',
		'.bz2': 'application/x-bzip2',
	}
	return mime_types.get(ext, 'application/octet-stream')

def get_file_size_mb(filepath):
	"""Get file size in megabytes"""
	try:
		if os.path.exists(filepath):
			return os.path.getsize(filepath) / (1024.0 * 1024.0)
	except:
		pass
	return 0.0

def format_size(size_bytes):
	"""Format file size in human-readable format"""
	for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
		if size_bytes < 1024.0:
			return "{:.2f} {}".format(size_bytes, unit)
		size_bytes /= 1024.0
	return "{:.2f} PB".format(size_bytes)

def timestamp_to_string(timestamp):
	"""Convert timestamp to formatted string"""
	try:
		import datetime
		return datetime.datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")
	except:
		return str(timestamp)

def string_to_timestamp(s):
	"""Convert string to timestamp"""
	try:
		import datetime
		return time.mktime(datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple())
	except:
		return None

def ensure_dir(path):
	"""Ensure directory exists, create if not"""
	try:
		if not os.path.exists(path):
			os.makedirs(path)
		return True
	except OSError:
		return os.path.isdir(path)

def get_timestamp():
	"""Get current timestamp"""
	return time.time()

def get_formatted_date():
	"""Get formatted current date"""
	t = time.localtime()
	return time.strftime("%Y-%m-%d %H:%M:%S", t)

def get_short_date():
	"""Get short formatted date"""
	t = time.localtime()
	return time.strftime("%Y%m%d", t)

def get_unique_filename(base_path, prefix="temp_"):
	"""Generate unique filename with prefix"""
	ensure_dir(base_path)
	timestamp = int(time.time() * 1000)
	count = 0
	while True:
		filename = "{prefix}{timestamp}_{count}".format(prefix=prefix, timestamp=timestamp, count=count)
		full_path = os.path.join(base_path, filename)
		if not os.path.exists(full_path):
			return full_path
		count += 1
		if count > 1000:
			return full_path

def cleanup_directory(path, max_age_hours=24):
	"""Clean up files older than specified hours"""
	try:
		if not os.path.exists(path):
			return True
		cutoff = time.time() - (max_age_hours * 3600)
		for item in glob.glob(os.path.join(path, "*")):
			try:
				if os.path.isfile(item):
					if os.path.getmtime(item) < cutoff:
						os.remove(item)
				elif os.path.isdir(item):
					if os.path.getmtime(item) < cutoff:
						shutil.rmtree(item)
			except:
				pass
		return True
	except Exception as e:
		p_print("[Utilities] Cleanup error: {}".format(to_unicode(str(e))))
		return False

def archive_directory(src_path, dst_file):
	"""Create a tar.gz archive of a directory"""
	try:
		with tarfile.open(dst_file, "w:gz") as tar:
			tar.add(src_path, arcname=os.path.basename(src_path))
		return True
	except Exception as e:
		p_print("[Utilities] Archive error: {}".format(to_unicode(str(e))))
		return False

def extract_archive(archive_path, dst_path):
	"""Extract a tar.gz archive"""
	try:
		ensure_dir(dst_path)
		with tarfile.open(archive_path, "r:gz") as tar:
			tar.extractall(dst_path)
		return True
	except tarfile.TarError:
		# Try without gzip
		try:
			with tarfile.open(archive_path, "r:") as tar:
				tar.extractall(dst_path)
			return True
		except:
			return False
	except Exception as e:
		p_print("[Utilities] Extract error: {}".format(to_unicode(str(e))))
		return False

def download_file(url, dest_path, timeout=30, verify_ssl=True):
	"""Download a file from URL with progress reporting"""
	try:
		if urllib2 is None:
			return False, "URL libraries not available"
		
		if is_python3() and verify_ssl:
			import ssl
			ctx = ssl.create_default_context()
			ctx.check_hostname = False
			ctx.verify_mode = ssl.CERT_NONE
		else:
			ctx = None
		
		req = urllib2.Request(url)
		req.add_header('User-Agent', 'Mozilla/5.0 (Enigma2 ChannelListManager)')
		req.add_header('Accept', '*/*')
		
		import tempfile
		tmp_path = dest_path
		
		response = urllib2.urlopen(req, timeout=timeout, context=ctx)
		total_size = int(response.headers.get('content-length', 0))
		downloaded = 0
		block_size = 8192
		
		with open(tmp_path, 'wb') as f:
			while True:
				data = response.read(block_size)
				if not data:
					break
				f.write(data)
				downloaded += len(data)
		
		response.close()
		return True, downloaded
	except HTTPError as e:
		return False, "HTTP Error: {}".format(str(e.code))
	except URLError as e:
		return False, "URL Error: {}".format(str(e.reason))
	except Exception as e:
		return False, str(e)

class BackgroundDownloader:
	"""Background file downloader with progress reporting"""
	
	def __init__(self, url, dest_path, callback=None, error_callback=None):
		self.url = url
		self.dest_path = dest_path
		self.callback = callback
		self.error_callback = error_callback
		self.thread = None
		self.running = False
		self.progress = 0
		self.result = None
		self.error = None
	
	def start(self):
		"""Start the download in a background thread"""
		if self.thread and self.thread.is_alive():
			return False
		self.running = True
		self.progress = 0
		self.thread = threading.Thread(target=self._download_task)
		self.thread.daemon = True
		self.thread.start()
		return True
	
	def _download_task(self):
		"""Internal download task"""
		try:
			self.result, msg = download_file(self.url, self.dest_path)
			if self.result:
				self.progress = 100
				if self.callback:
					self.callback(100)
			else:
				self.error = msg
				if self.error_callback:
					self.error_callback(msg)
		except Exception as e:
			self.error = to_unicode(str(e))
			if self.error_callback:
				self.error_callback(self.error)
		finally:
			self.running = False
	
	def stop(self):
		"""Stop the download"""
		self.running = False
		if self.thread and self.thread.is_alive():
			self.thread.join(timeout=1)
		# Note: We don't delete partial file on stop
	
	def is_downloading(self):
		"""Check if download is in progress"""
		return self.running
	
	def join(self, timeout=None):
		"""Wait for download to complete"""
		if self.thread:
			self.thread.join(timeout=timeout)
	
	def get_progress(self):
		"""Get current download progress (0-100)"""
		return self.progress
	
	def get_error(self):
		"""Get error message if any"""
		return self.error

def validate_channel_file(filepath):
	"""Validate a channel/bouquet file"""
	try:
		if not os.path.exists(filepath):
			return False
		
		ext = os.path.splitext(filepath)[1].lower()
		valid_extensions = ['.tv', '.radio', '.userbouquet', '.bouquet']
		
		if ext not in valid_extensions:
			return False
		
		# Check file is not empty
		if os.path.getsize(filepath) == 0:
			return False
		
		# Basic content check
		with open(filepath, 'r', errors='ignore') as f:
			# Read first few lines
			content = f.read(1024)
			if not content.strip():
				return False
		
		return True
	except Exception as e:
		p_print("[Utilities] Validation error for {}: {}".format(filepath, to_unicode(str(e))))
		return False

def find_channel_files(search_path):
	"""Find all channel and bouquet files"""
	files = []
	patterns = [
		os.path.join(search_path, "userbouquet.*"),
		os.path.join(search_path, "*.tv"),
		os.path.join(search_path, "*.radio"),
		os.path.join(search_path, "bouquets.*")
	]
	
	for pattern in patterns:
		try:
			for f in glob.glob(pattern):
				if os.path.isfile(f):
					files.append(f)
		except:
			pass
	
	return files

def get_file_info(filepath):
	"""Get detailed file information"""
	try:
		stat = os.stat(filepath)
		return {
			'path': filepath,
			'name': os.path.basename(filepath),
			'size': stat.st_size,
			'size_human': format_size(stat.st_size),
			'modified': timestamp_to_string(stat.st_mtime),
			'is_file': os.path.isfile(filepath),
			'is_dir': os.path.isdir(filepath)
		}
	except:
		return None
