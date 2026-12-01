# -*- coding: UTF-8 -*-
from __future__ import print_function
"""
Install Screen - Handle channel package installation
"""

import os
import sys
import shutil
import tarfile
import glob

# Compatibility
try:
	from Tools.Compatibility import is_python3, to_unicode, get_screen_resolution, safe_rmtree, safe_remove
except ImportError:
	is_python3 = lambda: sys.version_info[0] >= 3
	def to_unicode(s):
		if s is None:
			return u""
		if isinstance(s, bytes):
			return s.decode('utf-8', errors='replace')
		return str(s)
	get_screen_resolution = lambda: "HD"
	safe_rmtree = shutil.rmtree if os.path.exists else lambda x: None
	safe_remove = os.remove if os.path.exists else lambda x: None

try:
	from Tools.Compatibility import urllib2, HTTPError, URLError
except ImportError:
	urllib2 = None
	class HTTPError(Exception): pass
	class URLError(Exception): pass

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

try:
	from Components.ChannelManager import ChannelManager, ChannelPackage
except ImportError:
	class ChannelManager: pass
	class ChannelPackage: pass

try:
	from Components.BackupManager import BackupManager
except ImportError:
	from Components.BackupManager import BackupManager

try:
	from Components.FavoritesManager import FavoritesManager
except ImportError:
	from Components.Favorites import FavoritesManager

try:
	from enigma import eDVBDB
except ImportError:
	eDVBDB = None

# Enigma2 imports
try:
	from Screens.Screen import Screen
	from Components.Label import Label
	from Components.ActionMap import ActionMap
	from Components.ProgressBar import ProgressBar
	from Components.Button import Button
	from Menus import MainMenu
except ImportError:
	print("[ChannelListManager] Running in development mode")

# HD Skin
HD_SKIN = """
<screen position="center,center" size="850,600" title="Install Channel Package" backgroundColor="#101010">
	<eLabel position="0,0" zPosition="-10" size="850,600" backgroundColor="#101010" />
	<widget name="package_name" position="10,10" size="830,50" font="Regular;26" foregroundColor="#00ccff" halign="center" />
	<widget name="description" position="10,60" size="830,60" font="Regular;20" foregroundColor="#aaaaaa" halign="center" />
	<widget name="progress" position="10,130" size="830,30" />
	<widget name="status" position="10,170" size="830,40" font="Regular;22" foregroundColor="#ffffff" halign="center" />
	<widget name="progress_label" position="10,220" size="830,30" font="Regular;20" foregroundColor="#888888" halign="center" />
	
	<eLabel position="10,270" size="830,1" backgroundColor="#333333" />
	
	<widget name="backup_checkbox" position="20,290" size="810,40" font="Regular;22" foregroundColor="#ff8800" halign="center" />
	
	<eLabel cornerRadius="15" position="20,340" size="390,50" backgroundColor="#C11B17" transparent="0" />
	<widget name="backup_btn" position="25,345" size="380,40" font="Regular;20" halign="center" valign="center" zPosition="4" foregroundColor="#FFFFFF" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="15" position="440,340" size="390,50" backgroundColor="#347235" transparent="0" />
	<widget name="install_btn" position="445,345" size="380,40" font="Regular;20" halign="center" valign="center" zPosition="4" foregroundColor="#00FF00" backgroundColor="#000000" transparent="1" />
	
	<widget name="progress_bar" position="20,410" size="810,10" backgroundColor="#333333" />
	<widget name="progress_filler" position="20,410" size="0,10" backgroundColor="#347235" />
</screen>
"""

# FHD Skin
FHD_SKIN = """
<screen position="center,center" size="1920,1080" title="Install Channel Package" backgroundColor="#101010">
	<eLabel position="0,0" zPosition="-10" size="1920,1080" backgroundColor="#101010" />
	<widget name="package_name" position="10,10" size="1900,80" font="Regular;36" foregroundColor="#00ccff" halign="center" />
	<widget name="description" position="10,100" size="1900,100" font="Regular;28" foregroundColor="#aaaaaa" halign="center" />
	<widget name="progress" position="10,210" size="1900,40" />
	<widget name="status" position="10,260" size="1900,60" font="Regular;40" foregroundColor="#ffffff" halign="center" />
	<widget name="progress_label" position="10,330" size="1900,40" font="Regular;32" foregroundColor="#888888" halign="center" />
	
	<eLabel position="10,380" size="1900,2" backgroundColor="#333333" />
	
	<widget name="backup_checkbox" position="20,400" size="1880,60" font="Regular;32" foregroundColor="#ff8800" halign="center" />
	
	<eLabel cornerRadius="30" position="40,460" size="650,80" backgroundColor="#C11B17" transparent="0" />
	<widget name="backup_btn" position="45,465" size="640,70" font="Regular;36" halign="center" valign="center" zPosition="4" foregroundColor="#FFFFFF" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="30" position="740,460" size="650,80" backgroundColor="#347235" transparent="0" />
	<widget name="install_btn" position="745,465" size="640,70" font="Regular;36" halign="center" valign="center" zPosition="4" foregroundColor="#00FF00" backgroundColor="#000000" transparent="1" />
	
	<widget name="progress_bar" position="40,560" size="1840,15" backgroundColor="#333333" />
	<widget name="progress_filler" position="40,560" size="0,15" backgroundColor="#347235" />
</screen>
"""

class ChannelInstallScreen(Screen):
	"""Screen for installing channel packages"""
	
	def __init__(self, session, sources=None, **kwargs):
		"""Initialize install screen"""
		self.session = session
		self.sources = sources or {}
		self.selected_source = None
		self.backup_enabled = True
		self.download_path = None
		self.extract_path = None
		self.progress = 0
		self.status_text = "Ready"
		
		# Select skin
		screen_res = get_screen_resolution()
		self.skin = FHD_SKIN if screen_res == "FHD" else HD_SKIN
		
		Screen.__init__(self, session)
		
		# Initialize managers
		self.channel_manager = ChannelManager()
		self.backup_manager = BackupManager()
		self.downloader = DownloadManager()
		
		# Setup widgets
		self["package_name"] = Label("")
		self["description"] = Label("")
		self["progress"] = Label("")
		self["status"] = Label("Select a package and press Install")
		self["progress_label"] = Label("Progress: 0%")
		self["backup_checkbox"] = Label("[ ] Create backup before installation")
		self["backup_btn"] = Button("Create Backup")
		self["progress_bar"] = Button("")  # Used as background
		self["progress_filler"] = Label("")
		self["install_btn"] = Button("Install")
		
		# Setup actions
		self["actions"] = ActionMap(["OkCancelActions", "NavigationActions"],
			{
				"ok": self.start_install,
				"cancel": self.close,
				"red": self.close,
				"green": self.create_backup,
				"yellow": self.toggle_backup,
			}, -1)
		
		self.onLayoutFinish.append(self.select_first_source)
	
	def select_first_source(self):
		"""Select first source in the list"""
		if self.sources:
			first_key = list(self.sources.keys())[0]
			self.selected_source = first_key
			self.update_package_info()
	
	def update_package_info(self):
		"""Update package information display"""
		if self.selected_source and self.selected_source in self.sources:
			source = self.sources[self.selected_source]
			name = self.selected_source
			desc = source.get("description", "")
			
			self["package_name"].setText(name)
			self["description"].setText(desc[:200] if len(desc) > 200 else desc)
	
	def toggle_backup(self):
		"""Toggle backup checkbox"""
		self.backup_enabled = not self.backup_enabled
		if self.backup_enabled:
			self["backup_checkbox"].setText("[X] Create backup before installation")
		else:
			self["backup_checkbox"].setText("[ ] Create backup before installation")
	
	def create_backup(self):
		"""Create a backup"""
		result = self.backup_manager.create_backup("pre_install")
		if result['success']:
			self.session.open_with_callback(
				self._on_backup_complete,
				from Screens.MessageBox import MessageBox,
				"Backup created successfully!",
				MessageBox.TYPE_INFO
			)
		else:
			self.session.open(MessageBox, "Backup failed: {}".format(result['message']), MessageBox.TYPE_ERROR)
	
	def _on_backup_complete(self, answer):
		"""Handle backup completion"""
		pass  # Nothing needed
	
	def start_install(self):
		"""Start installation process"""
		from Screens.MessageBox import MessageBox
		
		if not self.selected_source:
			self.session.open(MessageBox, "Please select a channel package first", MessageBox.TYPE_INFO)
			return
		
		msg = "This will replace all current channels.\nInstall {}?".format(self.selected_source)
		self.session.openWithCallback(self.confirm_install, MessageBox, msg, MessageBox.TYPE_YESNO)
	
	def confirm_install(self, answer):
		"""Handle install confirmation"""
		if answer:
			self._do_install()
	
	def _do_install(self):
		"""Perform the installation"""
		if not self.selected_source or self.selected_source not in self.sources:
			return
		
		source = self.sources[self.selected_source]
		url = source["url"]
		filename = source.get("filename", "channels.tar.gz")
		
		# Set up paths
		self.download_path = "/tmp/{}_download".format(filename.replace('.', '_'))
		self.extract_path = "/tmp/channels_extract_{}".format(int(self.time.time()))
		
		try:
			self._set_status("Creating backup...")
			if self.backup_enabled:
				backup_result = self.backup_manager.create_backup("pre_channel_install")
				if not backup_result['success']:
					log_error("Backup failed: {}".format(backup_result['message']))
			
			self._set_status("Downloading {}...".format(self.selected_source))
			self._download_and_install(url, filename)
			
		except Exception as e:
			self._handle_error(str(e))
	
	def _download_and_install(self, url, filename):
		"""Download and install the package"""
		try:
			# Download
			result = self.downloader.download(url, self.download_path, timeout=120)
			
			if not result.get('success'):
				raise Exception("Download failed: {}".format(result.get('message', 'Unknown error')))
			
			# Extract
			self._set_status("Extracting files...")
			self._extract_archive()
			
			# Clean channel files
			self._set_status("Cleaning existing channels...")
			self._clean_channel_files()
			
			# Copy files
			self._set_status("Installing channels...")
			self._copy_files()
			
			# Reload
			self._set_status("Reloading channels...")
			self._reload_enigma2()
			
			# Cleanup
			self._cleanup_temp()
			
			self._set_status("Installation complete!")
			
			try:
				from Screens.MessageBox import MessageBox
				self.session.open(MessageBox, 
					"Channel package installed successfully!\n\nPlease restart your receiver.",
					MessageBox.TYPE_INFO,
					timeout=10
				)
			except:
				self.close()
				
		except Exception as e:
			self._handle_error(str(e))
	
	def _extract_archive(self):
		"""Extract downloaded archive"""
		try:
			self._set_progress(30)
			
			with tarfile.open(self.download_path, "r:gz") as tar:
				tar.extractall(self.extract_path)
		except tarfile.TarError:
			try:
				with tarfile.open(self.download_path, "r:") as tar:
					tar.extractall(self.extract_path)
			except Exception as e:
				raise Exception("Failed to extract archive: {}".format(str(e)))
		except Exception as e:
			raise Exception("Extraction failed: {}".format(str(e)))
	
	def _clean_channel_files(self):
		"""Clean existing channel files"""
		self._set_progress(50)
		
		try:
			files_to_remove = [
				'lamedb', 'lamedb5', 'blacklist', 'whitelist',
				'whitelist_streamrelay'
			]
			patterns_to_remove = [
				"*.tv", "*.radio", "*.del", "userbouquet.*", "bouquets.*"
			]
			
			for file_name in files_to_remove:
				file_path = os.path.join("/etc/enigma2", file_name)
				if os.path.exists(file_path):
					try:
						if os.path.isdir(file_path):
							shutil.rmtree(file_path)
						else:
							os.remove(file_path)
					except:
						pass
			
			for pattern in patterns_to_remove:
				for f in glob.glob(os.path.join("/etc/enigma2", pattern)):
					try:
						os.remove(f)
					except:
						pass
		except Exception as e:
			raise Exception("Failed to clean channel files: {}".format(str(e)))
	
	def _copy_files(self):
		"""Copy channel files from archive"""
		self._set_progress(80)
		
		try:
			settings_path = None
			
			# Find settings directory in extracted files
			for root, dirs, files in os.walk(self.extract_path):
				if "lamedb" in files:
					settings_path = root
					break
			
			if not settings_path:
				for root, dirs, files in os.walk(self.extract_path):
					if any(f.endswith('.tv') for f in files):
						settings_path = root
						break
			
			if not settings_path:
				settings_path = self.extract_path
			
			# Copy files
			for item in os.listdir(settings_path):
				src = os.path.join(settings_path, item)
				dst = os.path.join("/etc/enigma2", item)
				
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
			sat_src = os.path.join(self.extract_path, "etc", "tuxbox", "satellites.xml")
			if os.path.exists(sat_src):
				try:
					sat_dst = "/etc/tuxbox/satellites.xml"
					sat_dir = os.path.dirname(sat_dst)
					if not os.path.exists(sat_dir):
						os.makedirs(sat_dir)
					shutil.copy2(sat_src, sat_dst)
				except Exception as e:
					log_debug("Failed to copy satellites.xml: {}".format(str(e)))
					
		except Exception as e:
			raise Exception("Failed to copy files: {}".format(str(e)))
	
	def _reload_enigma2(self):
		"""Reload Enigma2 channel database"""
		self._set_progress(95)
		
		try:
			if eDVBDB:
				eDVBDB.getInstance().reloadServicelist()
				eDVBDB.getInstance().reloadBouquets()
		except Exception as e:
			log_debug("Failed to reload Enigma2: {}".format(str(e)))
	
	def _cleanup_temp(self):
		"""Clean up temporary files"""
		try:
			if self.download_path and os.path.exists(self.download_path):
				os.remove(self.download_path)
			if self.extract_path and os.path.exists(self.extract_path):
				shutil.rmtree(self.extract_path)
		except:
			pass
	
	def _set_status(self, text):
		"""Update status text"""
		self.status_text = text
		self["status"].setText(text)
	
	def _set_progress(self, percentage):
		"""Update progress"""
		self.progress = percentage
		self["progress_label"].setText("Progress: {}%".format(percentage))
	
	def _handle_error(self, error_msg):
		"""Handle installation error"""
		self._cleanup_temp()
		log_error("Installation failed: {}".format(error_msg))
		self["status"].setText("Error: {}".format(error_msg[:100]))
		
		try:
			from Screens.MessageBox import MessageBox
			self.session.open(MessageBox, "Installation failed!\n\n{}".format(error_msg), MessageBox.TYPE_ERROR)
		except:
			pass
	
	def close(self):
		"""Close screen and cleanup"""
		self._cleanup_temp()
		Screen.close(self)
