# -*- coding: UTF-8 -*-
from __future__ import print_function
"""
Backup Manager Module - Handle backup and restore operations
"""

import os
import sys
import shutil
import glob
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
	from Components.Updater import PLUGIN_VERSION
except ImportError:
	PLUGIN_VERSION = "2.0.0"

class BackupManager:
	"""Manages backup and restore of channel settings"""
	
	def __init__(self, max_backups=5, backup_dir=None):
		"""
		Initialize backup manager
		
		Args:
			max_backups: Maximum number of backups to keep
			backup_dir: Directory to store backups (default: /etc/enigma2/backups)
		"""
		self.max_backups = max_backups
		self.backup_dir = backup_dir or "/etc/enigma2/backups"
		self.settings_dir = "/etc/enigma2"
		self._ensure_backup_dir()
	
	def _ensure_backup_dir(self):
		"""Ensure backup directory exists"""
		try:
			if not os.path.exists(self.backup_dir):
				os.makedirs(self.backup_dir)
			return True
		except Exception as e:
			log_error("Failed to create backup directory: {}".format(str(e)))
			return False
	
	def create_backup(self, reason="manual"):
		"""
		Create a backup of current channel settings
		
		Args:
			reason: Reason for backup (displayed in backup info)
		
		Returns:
			dict: {'success': bool, 'backup_path': str, 'message': str}
		"""
		log_info("Creating backup...")
		
		result = {'success': False, 'backup_path': None, 'message': ''}
		
		try:
			# Create backup directory with timestamp
			timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
			backup_name = "backup_{}".format(timestamp)
			backup_path = os.path.join(self.backup_dir, backup_name)
			
			if not os.path.exists(backup_path):
				os.makedirs(backup_path)
			
			# Files to backup
			files_to_backup = [
				'lamedb',
				'lamedb5',
				'bouquets.tv',
				'bouquets.radio',
				'userbouquet.*',
				'bouquets.*',
				'blacklist',
				'whitelist',
				'whitelist_streamrelay'
			]
			
			
			import glob as glob_module
			for pattern in files_to_backup:
				for filepath in glob_module.glob(os.path.join(self.settings_dir, pattern)):
					try:
						dest = os.path.join(backup_path, os.path.basename(filepath))
						if os.path.isfile(filepath):
							shutil.copy2(filepath, dest)
						elif os.path.isdir(filepath):
							if os.path.exists(dest):
								shutil.rmtree(dest)
							shutil.copytree(filepath, dest)
					except Exception as e:
						log_debug("Failed to backup {}: {}".format(filepath, str(e)))
			
			# Backup satellites.xml if exists
			sat_src = "/etc/tuxbox/satellites.xml"
			if os.path.exists(sat_src):
				try:
					sat_dst = os.path.join(backup_path, "satellites.xml")
					shutil.copy2(sat_src, sat_dst)
				except Exception as e:
					log_debug("Failed to backup satellites.xml: {}".format(str(e)))
			
			# Create backup info file
			info_path = os.path.join(backup_path, "backup_info.txt")
			with open(info_path, 'w') as f:
				f.write("Backup created: {}\n".format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
				f.write("Plugin version: {}\n".format(PLUGIN_VERSION))
				f.write("Reason: {}\n".format(reason))
				f.write("Settings directory: {}\n".format(self.settings_dir))
			
			result['success'] = True
			result['backup_path'] = backup_path
			result['message'] = "Backup created successfully at {}".format(backup_name)
			
			log_info("Backup created: {}".format(backup_name))
			
		except Exception as e:
			error_msg = to_unicode(str(e))
			result['message'] = "Backup failed: {}".format(error_msg)
			log_error(result['message'])
		
		return result
	
	def restore_backup(self, backup_path):
		"""
		Restore channel settings from backup
		
		Args:
			backup_path: Path to backup directory
		
		Returns:
			dict: {'success': bool, 'message': str}
		"""
		log_info("Restoring from backup: {}".format(backup_path))
		
		result = {'success': False, 'message': ''}
		
		try:
			if not backup_path or not os.path.exists(backup_path):
				result['message'] = "Backup not found"
				return result
			
			# Remove current files
			files_to_remove = [
				'lamedb', 'lamedb5', 'bouquets.tv', 'bouquets.radio',
				'userbouquet.*', 'bouquets.*', 'blacklist', 'whitelist',
				'whitelist_streamrelay'
			]
			
			for pattern in files_to_remove:
				import glob as glob_module
				for filepath in glob_module.glob(os.path.join(self.settings_dir, pattern)):
					try:
						if os.path.isfile(filepath):
							os.remove(filepath)
						elif os.path.isdir(filepath):
							shutil.rmtree(filepath)
					except:
						pass
			
			# Restore files from backup
			backup_files = os.listdir(backup_path)
			for filename in backup_files:
				if filename == "backup_info.txt":
					continue
				src = os.path.join(backup_path, filename)
				dst = os.path.join(self.settings_dir, filename)
				try:
					if os.path.isdir(src):
						if os.path.exists(dst):
							shutil.rmtree(dst)
						shutil.copytree(src, dst)
					else:
						shutil.copy2(src, dst)
				except Exception as e:
					log_debug("Failed to restore {}: {}".format(filename, str(e)))
			
			# Restore satellites.xml if exists in backup
			sat_src = os.path.join(backup_path, "satellites.xml")
			if os.path.exists(sat_src):
				sat_dst = "/etc/tuxbox/satellites.xml"
				try:
					os.makedirs(os.path.dirname(sat_dst), exist_ok=True)
					shutil.copy2(sat_src, sat_dst)
				except Exception as e:
					log_debug("Failed to restore satellites.xml: {}".format(str(e)))
			
			result['success'] = True
			result['message'] = "Restored successfully from backup"
			
			log_info("Restore completed: {}".format(os.path.basename(backup_path)))
			
		except Exception as e:
			error_msg = to_unicode(str(e))
			result['message'] = "Restore failed: {}".format(error_msg)
			log_error(result['message'])
		
		return result
	
	def list_backups(self):
		"""
		List all available backups
		
		Returns:
			list: List of dicts with backup info, sorted by date (newest first)
		"""
		backups = []
		
		try:
			if not os.path.exists(self.backup_dir):
				return backups
			
			for backup_name in os.listdir(self.backup_dir):
				backup_path = os.path.join(self.backup_dir, backup_name)
				if not os.path.isdir(backup_path):
					continue
				
				info_path = os.path.join(backup_path, "backup_info.txt")
				backup_info = {
					'name': backup_name,
					'path': backup_path,
					'date': None,
					'reason': 'unknown',
					'version': 'unknown',
					'size': 0
				}
				
				# Read backup info
				try:
					with open(info_path, 'r') as f:
						for line in f:
							line = line.strip()
							if ':' in line:
								key, value = line.split(':', 1)
								key = key.strip().lower()
								value = value.strip()
								if 'date' in key:
									backup_info['date'] = value
								elif 'reason' in key:
									backup_info['reason'] = value
								elif 'version' in key:
									backup_info['version'] = value
				except:
					pass
				
				# Calculate backup size
				try:
					for root, dirs, files in os.walk(backup_path):
						for f in files:
							try:
								backup_info['size'] += os.path.getsize(os.path.join(root, f))
							except:
								pass
				except:
					pass
				
				backups.append(backup_info)
		
		except Exception as e:
			log_error("Failed to list backups: {}".format(str(e)))
		
		# Sort by date (newest first)
		backups.sort(key=lambda x: x['name'], reverse=True)
		
		return backups
	
	def delete_backup(self, backup_path):
		"""
		Delete a backup
		
		Args:
			backup_path: Path to backup directory
		
		Returns:
			bool: True if deleted successfully
		"""
		try:
			if os.path.exists(backup_path):
				shutil.rmtree(backup_path)
				log_info("Backup deleted: {}".format(backup_path))
				return True
		except Exception as e:
			log_error("Failed to delete backup: {}".format(str(e)))
		return False
	
	def cleanup_old_backups(self):
		"""
		Remove old backups, keeping only the most recent ones
		
		Returns:
			int: Number of backups deleted
		"""
		backups = self.list_backups()
		deleted_count = 0
		
		while len(backups) > self.max_backups:
			oldest = backups.pop()
			if self.delete_backup(oldest['path']):
				deleted_count += 1
		
		return deleted_count
	
	def get_backup_info(self, backup_path):
		"""
		Get detailed info for a backup
		
		Args:
			backup_path: Path to backup
		
		Returns:
			dict: Backup information
		"""
		backup = self.list_backups()
		for b in backup:
			if b['path'] == backup_path:
				return b
		return None


def create_backup_instance(max_backups=5):
	"""Create a BackupManager instance"""
	return BackupManager(max_backups=max_backups)
