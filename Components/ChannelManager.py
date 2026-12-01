# -*- coding: UTF-8 -*-
from __future__ import print_function
"""
Channel Manager Module - Handle channel and bouquet operations
"""

import os
import sys
import shutil
import glob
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
	from enigma import eDVBDB
except ImportError:
	eDVBDB = None

class ChannelManager:
	"""Manages channel and bouquet operations"""
	
	def __init__(self, settings_dir="/etc/enigma2"):
		"""
		Initialize channel manager
		
		Args:
			settings_dir: Path to Enigma2 settings directory
		"""
		self.settings_dir = settings_dir
		self.temp_dir = "/tmp/channel_manager_temp"
		self._ensure_temp_dir()
	
	def _ensure_temp_dir(self):
		"""Ensure temp directory exists"""
		try:
			if not os.path.exists(self.temp_dir):
				os.makedirs(self.temp_dir)
		except Exception as e:
			log_debug("Failed to create temp dir: {}".format(str(e)))
	
	def reload_channel_list(self):
		"""
		Reload channel list in Enigma2
		
		Returns:
			bool: True if successful
		"""
		try:
			if eDVBDB:
				eDVBDB.getInstance().reloadServicelist()
				eDVBDB.getInstance().reloadBouquets()
				return True
		except Exception as e:
			log_error("Failed to reload channel list: {}".format(str(e)))
		return False
	
	def restart_enigma2(self):
		"""Restart Enigma2 service"""
		try:
			if os.path.exists("/usr/bin/systemctl"):
				os.system("systemctl restart enigma2")
			else:
				os.system("killall -9 enigma2")
			return True
		except Exception as e:
			log_error("Failed to restart Enigma2: {}".format(str(e)))
		return False
	
	def find_channel_files(self):
		"""
		Find all channel and bouquet files
		
		Returns:
			list: List of file paths
		"""
		files = []
		patterns = [
			os.path.join(self.settings_dir, "userbouquet.*"),
			os.path.join(self.settings_dir, "*.tv"),
			os.path.join(self.settings_dir, "*.radio"),
			os.path.join(self.settings_dir, "bouquets.*")
		]
		
		for pattern in patterns:
			try:
				for f in glob.glob(pattern):
					if os.path.isfile(f):
						files.append(f)
			except:
				pass
		
		return files
	
	def get_bouquet_names(self):
		"""
		Get list of all bouquet names
		
		Returns:
			list: Bouquet names
		"""
		bouquets = []
		
		# Find bouquet definition files
		try:
			for f in glob.glob(os.path.join(self.settings_dir, "bouquets.*")):
				try:
					with open(f, 'r') as file:
						for line in file:
							line = line.strip()
							if line.startswith("#EXTINF:"):
								# Extract bouquet name
								continue
							elif line and not line.startswith("#"):
								# This should be a channel or bouquet name
								if "bouquet" in line.lower() or ":" in line:
									bouquets.append(line)
				except:
					pass
		except:
			pass
		
		return bouquets
	
	def extract_channel_package(self, archive_path, extract_path=None):
		"""
		Extract a channel package archive
		
		Args:
			archive_path: Path to tar.gz archive
			extract_path: Destination path (default: temp dir)
		
		Returns:
			dict: {'success': bool, 'extract_path': str, 'message': str}
		"""
		import tarfile
		
		result = {'success': False, 'extract_path': None, 'message': ''}
		
		try:
			if not os.path.exists(archive_path):
				result['message'] = "Archive not found"
				return result
			
			if extract_path is None:
				extract_path = os.path.join(self.temp_dir, "extract_{}".format(int(datetime.now().timestamp())))
			
			# Create extract dir
			if not os.path.exists(extract_path):
				os.makedirs(extract_path)
			
			# Extract based on archive type
			try:
				with tarfile.open(archive_path, "r:gz") as tar:
					tar.extractall(extract_path)
			except:
				try:
					with tarfile.open(archive_path, "r:") as tar:
						tar.extractall(extract_path)
				except Exception as e:
					result['message'] = "Failed to extract archive: {}".format(str(e))
					return result
			
			# Find settings directory in extracted content
			settings_path = None
			for root, dirs, files in os.walk(extract_path):
				if "lamedb" in files:
					settings_path = root
					break
			
			if settings_path is None:
				for root, dirs, files in os.walk(extract_path):
					if any(f.endswith('.tv') for f in files):
						settings_path = root
						break
			
			if settings_path is None:
				# Check for etc folder structure
				etc_path = os.path.join(extract_path, "etc")
				if os.path.exists(etc_path):
					settings_path = etc_path
				else:
					settings_path = extract_path
			
			result['success'] = True
			result['extract_path'] = settings_path
			result['message'] = "Extracted successfully"
			log_info("Channel package extracted to: {}".format(settings_path))
			
		except Exception as e:
			error_msg = to_unicode(str(e))
			result['message'] = "Extraction failed: {}".format(error_msg)
			log_error(result['message'])
		
		return result
	
	def install_channel_package(self, source_path, clean_existing=True):
		"""
		Install channel files from extracted package
		
		Args:
			source_path: Source directory with channel files
			clean_existing: Whether to remove existing files first
		
		Returns:
			dict: {'success': bool, 'message': str}
		"""
		result = {'success': False, 'message': ''}
		
		try:
			if not os.path.exists(source_path):
				result['message'] = "Source path not found"
				return result
			
			# Clean existing files if requested
			if clean_existing:
				files_to_remove = [
					'lamedb', 'lamedb5', 'blacklist', 'whitelist',
					'whitelist_streamrelay'
				]
				patterns_to_remove = [
					"*.tv", "*.radio", "*.del", "userbouquet.*", "bouquets.*"
				]
				
				for file_path in files_to_remove:
					full_path = os.path.join(self.settings_dir, file_path)
					try:
						if os.path.exists(full_path):
							if os.path.isdir(full_path):
								shutil.rmtree(full_path)
							else:
								os.remove(full_path)
					except:
						pass
				
				for pattern in patterns_to_remove:
					for f in glob.glob(os.path.join(self.settings_dir, pattern)):
						try:
							os.remove(f)
						except:
							pass
			
			# Copy files from source to settings directory
			for item in os.listdir(source_path):
				src = os.path.join(source_path, item)
				dst = os.path.join(self.settings_dir, item)
				
				try:
					if os.path.isdir(src):
						if os.path.exists(dst):
							shutil.rmtree(dst)
						shutil.copytree(src, dst)
					else:
						shutil.copy2(src, dst)
				except Exception as e:
					log_debug("Failed to copy {}: {}".format(item, str(e)))
					continue
			
			# Copy satellites.xml if present
			sat_src = os.path.join(source_path, "..", "..", "etc", "tuxbox", "satellites.xml")
			if os.path.exists(sat_src):
				try:
					sat_dst = "/etc/tuxbox/satellites.xml"
					sat_dir = os.path.dirname(sat_dst)
					if not os.path.exists(sat_dir):
						os.makedirs(sat_dir)
					shutil.copy2(sat_src, sat_dst)
				except Exception as e:
					log_debug("Failed to copy satellites.xml: {}".format(str(e)))
			
			result['success'] = True
			result['message'] = "Channel package installed successfully"
			log_info("Channel package installed from: {}".format(source_path))
			
		except Exception as e:
			error_msg = to_unicode(str(e))
			result['message'] = "Installation failed: {}".format(error_msg)
			log_error(result['message'])
		
		return result
	
	def clean_temp_files(self):
		"""Clean up temporary files"""
		try:
			if os.path.exists(self.temp_dir):
				shutil.rmtree(self.temp_dir)
		except:
			pass
	
	def get_channel_stats(self):
		"""
		Get statistics about current channels
		
		Returns:
			dict: Channel statistics
		"""
		stats = {
			'total_channels': 0,
			'tv_channels': 0,
			'radio_channels': 0,
			'bouquets': 0,
			'satellites': 0
		}
		
		try:
			# Count TV channels
			for f in glob.glob(os.path.join(self.settings_dir, "userbouquet.*.tv")):
				try:
					with open(f, 'r') as file:
						stats['tv_channels'] += sum(1 for line in file if line.startswith("#EXTINF:"))
				except:
					pass
			
			# Count radio channels
			for f in glob.glob(os.path.join(self.settings_dir, "userbouquet.*.radio")):
				try:
					with open(f, 'r') as file:
						stats['radio_channels'] += sum(1 for line in file if line.startswith("#EXTINF:"))
				except:
					pass
			
			# Count bouquets
			for f in glob.glob(os.path.join(self.settings_dir, "bouquets.*")):
				try:
					with open(f, 'r') as file:
						stats['bouquets'] += sum(1 for line in file if line.startswith("#EXTINF:"))
				except:
					pass
			
			stats['total_channels'] = stats['tv_channels'] + stats['radio_channels']
			
			# Try to get satellite count
			sat_path = "/etc/tuxbox/satellites.xml"
			if os.path.exists(sat_path):
				try:
					with open(sat_path, 'r') as f:
						content = f.read()
						stats['satellites'] = content.count('<satellite')
				except:
					pass
			
		except Exception as e:
			log_debug("Failed to get channel stats: {}".format(str(e)))
		
		return stats


class ChannelPackage:
	"""Represents a channel package/bouquet"""
	
	def __init__(self, name, description="", url="", size=0, category="", version="", release_date="", changelog=""):
		"""
		Initialize channel package
		
		Args:
			name: Package name
			description: Package description
			url: Download URL
			size: File size in bytes
			category: Package category
			version: Package version
		 release_date: Release date string
			changelog: Release changelog
		"""
		self.name = name
		self.description = description
		self.url = url
		self.size = size
		self.category = category
		self.version = version
		self.release_date = release_date
		self.changelog = changelog
		self.last_updated = None
		self.is_favorite = False
		self.rating = 0
		self.downloads = 0
	
	def to_dict(self):
		"""Convert to dictionary"""
		return {
			'name': self.name,
			'description': self.description,
			'url': self.url,
			'size': self.size,
			'category': self.category,
			'version': self.version,
			'release_date': self.release_date,
			'changelog': self.changelog
		}
	
	@classmethod
	def from_dict(cls, data):
		"""Create from dictionary"""
		return cls(
			name=data.get('name', ''),
			description=data.get('description', ''),
			url=data.get('url', ''),
			size=data.get('size', 0),
			category=data.get('category', ''),
			version=data.get('version', ''),
			release_date=data.get('release_date', ''),
			changelog=data.get('changelog', '')
		)
