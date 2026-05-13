"""
Enhanced Streaming Audio Player
Multiple approaches for playing streaming audio URLs
"""

import pygame
import threading
import time
import requests
import io
import tempfile
import os
from urllib.parse import urlparse
import subprocess
import sys

class StreamingAudioPlayer:
    """Enhanced streaming audio player with multiple approaches"""
    
    def __init__(self):
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)
        self.is_playing = False
        self.current_stream = None
        self.volume = 0.7
        self.stream_thread = None
        self.temp_file = None
        
    def approach_1_direct_url(self, url, station_name="Unknown"):
        """
        Approach 1: Direct URL loading with pygame
        Best for: MP3 streams, simple URLs
        """
        try:
            print(f"🎵 [Direct URL] Connecting to {station_name}...")
            
            if self.is_playing:
                self.stop_stream()
            
            # Direct URL loading
            pygame.mixer.music.load(url)
            pygame.mixer.music.set_volume(self.volume)
            pygame.mixer.music.play()
            
            self.is_playing = True
            self.current_stream = url
            print(f"🔊 [Direct URL] Now playing: {station_name}")
            return True
            
        except Exception as e:
            print(f"❌ [Direct URL] Error: {e}")
            return False
    
    def approach_2_chunked_streaming(self, url, station_name="Unknown", chunk_size=8192):
        """
        Approach 2: Chunked streaming with buffering
        Best for: Long streams, unreliable connections
        """
        try:
            print(f"🎵 [Chunked] Connecting to {station_name}...")
            
            if self.is_playing:
                self.stop_stream()
            
            # Start streaming in separate thread
            self.stream_thread = threading.Thread(
                target=self._chunked_stream_worker,
                args=(url, station_name, chunk_size)
            )
            self.stream_thread.daemon = True
            self.stream_thread.start()
            
            return True
            
        except Exception as e:
            print(f"❌ [Chunked] Error: {e}")
            return False
    
    def _chunked_stream_worker(self, url, station_name, chunk_size):
        """Worker for chunked streaming"""
        try:
            response = requests.get(url, stream=True, timeout=10)
            response.raise_for_status()
            
            # Create temporary file for buffering
            self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
            
            print(f"🔊 [Chunked] Now playing: {station_name}")
            
            # Stream chunks to temporary file
            for chunk in response.iter_content(chunk_size=chunk_size):
                if not self.is_playing:
                    break
                    
                if chunk:
                    self.temp_file.write(chunk)
                    self.temp_file.flush()
                    
                    # If this is the first chunk, start playing
                    if self.temp_file.tell() > chunk_size * 2:  # Buffer a bit
                        if not pygame.mixer.music.get_busy():
                            self.temp_file.seek(0)
                            pygame.mixer.music.load(self.temp_file.name)
                            pygame.mixer.music.set_volume(self.volume)
                            pygame.mixer.music.play()
                            self.is_playing = True
                            self.current_stream = url
            
        except Exception as e:
            print(f"❌ [Chunked] Streaming error: {e}")
            self.is_playing = False
        finally:
            if self.temp_file:
                self.temp_file.close()
                try:
                    os.unlink(self.temp_file.name)
                except:
                    pass
    
    def approach_3_vlc_backend(self, url, station_name="Unknown"):
        """
        Approach 3: Using VLC as backend (requires python-vlc)
        Best for: Complex streams, multiple formats
        """
        try:
            import vlc
            print(f"🎵 [VLC] Connecting to {station_name}...")
            
            if self.is_playing:
                self.stop_stream()
            
            # Create VLC instance
            self.vlc_instance = vlc.Instance('--intf', 'dummy')
            self.vlc_player = self.vlc_instance.media_player_new()
            
            # Create media from URL
            media = self.vlc_instance.media_new(url)
            self.vlc_player.set_media(media)
            
            # Set volume and play
            self.vlc_player.audio_set_volume(int(self.volume * 100))
            self.vlc_player.play()
            
            self.is_playing = True
            self.current_stream = url
            print(f"🔊 [VLC] Now playing: {station_name}")
            return True
            
        except ImportError:
            print("❌ [VLC] python-vlc not installed. Install with: pip install python-vlc")
            return False
        except Exception as e:
            print(f"❌ [VLC] Error: {e}")
            return False
    
    def approach_4_ffmpeg_backend(self, url, station_name="Unknown"):
        """
        Approach 4: Using FFmpeg as backend
        Best for: Maximum compatibility, all formats
        """
        try:
            print(f"🎵 [FFmpeg] Connecting to {station_name}...")
            
            if self.is_playing:
                self.stop_stream()
            
            # Start FFmpeg process
            self.ffmpeg_process = subprocess.Popen([
                'ffmpeg', '-i', url, '-f', 'wav', '-'
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # Start streaming in separate thread
            self.stream_thread = threading.Thread(
                target=self._ffmpeg_stream_worker,
                args=(station_name,)
            )
            self.stream_thread.daemon = True
            self.stream_thread.start()
            
            return True
            
        except FileNotFoundError:
            print("❌ [FFmpeg] FFmpeg not found. Please install FFmpeg.")
            return False
        except Exception as e:
            print(f"❌ [FFmpeg] Error: {e}")
            return False
    
    def _ffmpeg_stream_worker(self, station_name):
        """Worker for FFmpeg streaming"""
        try:
            print(f"🔊 [FFmpeg] Now playing: {station_name}")
            
            # Read FFmpeg output and play with pygame
            audio_data = io.BytesIO()
            
            while self.is_playing and self.ffmpeg_process.poll() is None:
                chunk = self.ffmpeg_process.stdout.read(4096)
                if chunk:
                    audio_data.write(chunk)
                    
                    # Start playing after some buffering
                    if audio_data.tell() > 16384:  # 16KB buffer
                        audio_data.seek(0)
                        pygame.mixer.music.load(audio_data)
                        pygame.mixer.music.set_volume(self.volume)
                        pygame.mixer.music.play()
                        self.is_playing = True
                        self.current_stream = "ffmpeg_stream"
                        break
            
        except Exception as e:
            print(f"❌ [FFmpeg] Streaming error: {e}")
            self.is_playing = False
    
    def pause_stream(self):
        """Pause the current stream"""
        if self.is_playing:
            if hasattr(self, 'vlc_player'):
                self.vlc_player.pause()
            else:
                pygame.mixer.music.pause()
            print("⏸️  Stream paused")
    
    def resume_stream(self):
        """Resume the paused stream"""
        if self.is_playing:
            if hasattr(self, 'vlc_player'):
                self.vlc_player.play()
            else:
                pygame.mixer.music.unpause()
            print("▶️  Stream resumed")
    
    def stop_stream(self):
        """Stop the current stream"""
        self.is_playing = False
        
        # Stop pygame
        pygame.mixer.music.stop()
        
        # Stop VLC if running
        if hasattr(self, 'vlc_player'):
            self.vlc_player.stop()
        
        # Stop FFmpeg if running
        if hasattr(self, 'ffmpeg_process'):
            self.ffmpeg_process.terminate()
        
        # Clean up temp file
        if self.temp_file:
            try:
                self.temp_file.close()
                os.unlink(self.temp_file.name)
            except:
                pass
        
        self.current_stream = None
        print("⏹️  Stream stopped")
    
    def set_volume(self, volume):
        """Set volume (0.0 to 1.0)"""
        self.volume = max(0.0, min(1.0, volume))
        
        if hasattr(self, 'vlc_player'):
            self.vlc_player.audio_set_volume(int(self.volume * 100))
        else:
            pygame.mixer.music.set_volume(self.volume)
        
        print(f"🔊 Volume set to {int(self.volume * 100)}%")
    
    def get_status(self):
        """Get current streaming status"""
        return {
            'is_playing': self.is_playing,
            'current_stream': self.current_stream,
            'volume': self.volume
        }


class StreamingDemo:
    """Demo class to showcase different streaming approaches"""
    
    def __init__(self):
        self.player = StreamingAudioPlayer()
        
    def run_demo(self):
        """Run interactive demo"""
        print("🎵 ENHANCED STREAMING AUDIO DEMO")
        print("="*50)
        
        # Sample streaming URLs
        stations = {
            "BBC Radio 1": "http://stream.live.vc.bbcmedia.co.uk/bbc_radio_one",
            "Radio France": "http://direct.franceinfo.fr/live/franceinfo-midfi.mp3",
            "Jazz Radio": "http://jazz-wr13.ice.infomaniak.ch/jazz-wr13-128.mp3"
        }
        
        while True:
            print("\n🎛️  STREAMING APPROACHES")
            print("="*30)
            print("1. Direct URL (pygame)")
            print("2. Chunked Streaming")
            print("3. VLC Backend")
            print("4. FFmpeg Backend")
            print("5. Show available stations")
            print("6. Exit")
            
            choice = input("\nSelect approach (1-6): ").strip()
            
            if choice == "1":
                self._test_approach("Direct URL", self.player.approach_1_direct_url, stations)
            elif choice == "2":
                self._test_approach("Chunked Streaming", self.player.approach_2_chunked_streaming, stations)
            elif choice == "3":
                self._test_approach("VLC Backend", self.player.approach_3_vlc_backend, stations)
            elif choice == "4":
                self._test_approach("FFmpeg Backend", self.player.approach_4_ffmpeg_backend, stations)
            elif choice == "5":
                self._show_stations(stations)
            elif choice == "6":
                self.player.stop_stream()
                break
            else:
                print("Invalid choice")
    
    def _test_approach(self, approach_name, method, stations):
        """Test a specific streaming approach"""
        print(f"\n🎧 Testing {approach_name}")
        self._show_stations(stations)
        
        try:
            choice = int(input("\nSelect station (1-3): ")) - 1
            station_names = list(stations.keys())
            station_urls = list(stations.values())
            
            if 0 <= choice < len(stations):
                selected_name = station_names[choice]
                selected_url = station_urls[choice]
                
                if method(selected_url, selected_name):
                    self._show_controls()
                else:
                    print(f"❌ Failed to start {approach_name}")
            else:
                print("Invalid selection")
                
        except (ValueError, KeyboardInterrupt):
            print("Demo cancelled")
    
    def _show_stations(self, stations):
        """Show available stations"""
        print("\n📻 Available Stations:")
        for i, (name, url) in enumerate(stations.items(), 1):
            print(f"{i}. {name}")
            print(f"   URL: {url}")
    
    def _show_controls(self):
        """Show streaming controls"""
        print("\n🎛️  CONTROLS")
        print("p - Pause | r - Resume | s - Stop | +/- - Volume | q - Quit")
        
        while self.player.is_playing:
            try:
                command = input().strip().lower()
                
                if command == 'p':
                    self.player.pause_stream()
                elif command == 'r':
                    self.player.resume_stream()
                elif command == 's':
                    self.player.stop_stream()
                    break
                elif command == '+':
                    new_vol = min(1.0, self.player.volume + 0.1)
                    self.player.set_volume(new_vol)
                elif command == '-':
                    new_vol = max(0.0, self.player.volume - 0.1)
                    self.player.set_volume(new_vol)
                elif command == 'q':
                    self.player.stop_stream()
                    break
                    
            except KeyboardInterrupt:
                self.player.stop_stream()
                break


if __name__ == "__main__":
    demo = StreamingDemo()
    demo.run_demo()
