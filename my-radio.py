import pygame
import threading
import time
from urllib.parse import urlparse


class AudioStreamer:
    def __init__(self):
        pygame.mixer.init()
        self.is_playing = False
        self.current_stream = None
        self.volume = 0.7
        
    def stream_from_url(self, url, station_name="Unknown"):
        """Stream audio from a URL"""
        try:
            print(f"🎵 Connecting to {station_name}...")
            
            # Stop any current playback
            if self.is_playing:
                self.stop_stream()
            
            # Start streaming in a separate thread
            self.stream_thread = threading.Thread(
                target=self._stream_worker, 
                args=(url, station_name)
            )
            self.stream_thread.daemon = True
            self.stream_thread.start()
            
            return True
            
        except Exception as e:
            print(f"❌ Error starting stream: {e}")
            return False
    
    def _stream_worker(self, url, station_name):
        """Worker thread for streaming audio"""
        try:
            # For streaming URLs, we need to use pygame.mixer.Sound with a different approach
            # or use an external library like requests to download and play chunks
            # Here's a corrected approach using pygame's streaming capabilities:
            # Load and play the stream
            pygame.mixer.music.load(url)
            pygame.mixer.music.set_volume(self.volume)
            pygame.mixer.music.play()
            
            self.is_playing = True
            self.current_stream = url
            
            print(f"🔊 Now playing: {station_name}")
            print("Press 'p' to pause, 'r' to resume, 's' to stop, 'q' to quit")
            
            # Keep the stream alive
            while self.is_playing and pygame.mixer.music.get_busy():
                time.sleep(0.1)
                
        except Exception as e:
            print(f"❌ Streaming error: {e}")
            self.is_playing = False
    
    def pause_stream(self):
        """Pause the current stream"""
        if self.is_playing:
            pygame.mixer.music.pause()
            print("⏸️  Stream paused")
    
    def resume_stream(self):
        """Resume the paused stream"""
        if self.is_playing:
            pygame.mixer.music.unpause()
            print("▶️  Stream resumed")
    
    def stop_stream(self):
        """Stop the current stream"""
        self.is_playing = False
        pygame.mixer.music.stop()
        self.current_stream = None
        print("⏹️  Stream stopped")
    
    def set_volume(self, volume):
        """Set volume (0.0 to 1.0)"""
        self.volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.volume)
        print(f"🔊 Volume set to {int(self.volume * 100)}%")
    
    def get_status(self):
        """Get current streaming status"""
        return {
            'is_playing': self.is_playing,
            'current_stream': self.current_stream,
            'volume': self.volume
        }


class RadioUI:
    def __init__(self):
        self.streamer = AudioStreamer()
        self.running = True
        
    def display_controls(self):
        """Display streaming controls"""
        print("\n" + "="*50)
        print("🎛️  RADIO CONTROLS")
        print("="*50)
        print("p - Pause stream")
        print("r - Resume stream") 
        print("s - Stop stream")
        print("+ - Increase volume")
        print("- - Decrease volume")
        print("i - Show stream info")
        print("q - Quit radio")
        print("="*50)
    
    def handle_input(self):
        """Handle user input for radio controls"""
        while self.running:
            try:
                if self.streamer.is_playing:
                    # Non-blocking input check
                    import sys
                    import select
                    
                    if sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
                        command = input().strip().lower()
                        
                        if command == 'p':
                            self.streamer.pause_stream()
                        elif command == 'r':
                            self.streamer.resume_stream()
                        elif command == 's':
                            self.streamer.stop_stream()
                        elif command == '+':
                            new_vol = min(1.0, self.streamer.volume + 0.1)
                            self.streamer.set_volume(new_vol)
                        elif command == '-':
                            new_vol = max(0.0, self.streamer.volume - 0.1)
                            self.streamer.set_volume(new_vol)
                        elif command == 'i':
                            status = self.streamer.get_status()
                            print(f"📊 Status: {'Playing' if status['is_playing'] else 'Stopped'}")
                            print(f"🔊 Volume: {int(status['volume'] * 100)}%")
                            if status['current_stream']:
                                print(f"🌐 Stream: {status['current_stream']}")
                        elif command == 'q':
                            self.streamer.stop_stream()
                            self.running = False
                            break
                else:
                    time.sleep(0.1)
                    
            except KeyboardInterrupt:
                self.streamer.stop_stream()
                self.running = False
                break
            except Exception as e:
                print(f"Input error: {e}")
                time.sleep(0.1)
    
    def start_radio_session(self, station_url, station_name):
        """Start a complete radio session"""
        print(f"\n🎧 Starting Radio Session: {station_name}")
        self.display_controls()
        
        # Start streaming
        if self.streamer.stream_from_url(station_url, station_name):
            # Start input handler in separate thread
            input_thread = threading.Thread(target=self.handle_input)
            input_thread.daemon = True
            input_thread.start()
            
            # Keep main thread alive
            try:
                while self.running and self.streamer.is_playing:
                    time.sleep(0.1)
            except KeyboardInterrupt:
                pass
            finally:
                self.streamer.stop_stream()
                print("\n👋 Radio session ended")


# Enhanced radio class with streaming capabilities
class StreamingRadio():
    def __init__(self):
        super().__init__()
        self.ui = RadioUI()
        
    def play_station_with_ui(self, url, name):
        """Play station with full UI controls"""
        self.ui.start_radio_session(url, name)
        
    def quick_play(self, url, name):
        """Quick play without UI controls"""
        streamer = AudioStreamer()
        if streamer.stream_from_url(url, name):
            try:
                while streamer.is_playing:
                    time.sleep(0.1)
            except KeyboardInterrupt:
                streamer.stop_stream()
    
    def get_popular_stations(self, country=None, genre=None):
        """Get popular radio stations by country or genre"""
        return {
            "BBC Radio 1": "http://stream.live.vc.bbcmedia.co.uk/bbc_radio_one",
            "Radio France": "http://direct.franceinfo.fr/live/franceinfo-midfi.mp3",
            "Jazz Radio": "http://jazz-wr13.ice.infomaniak.ch/jazz-wr13-128.mp3"
        }
    
    def search_stations(self, country=None, genre=None):
        """Search for radio stations by country or genre"""
        return self.get_popular_stations(country, genre)

    def list_stations(self, stations):
        """List radio stations"""
        for name, url in stations.items():
            print(f"{name}: {url}")
     

# Example usage function
def demo_streaming_radio():
    """Demonstrate streaming radio functionality"""
    print("🎵 Streaming Radio Demo")
    print("="*40)
    
    # Sample radio stations (these are real streaming URLs)
    stations = {
        "BBC Radio 1": "http://stream.live.vc.bbcmedia.co.uk/bbc_radio_one",
        "Radio France": "http://direct.franceinfo.fr/live/franceinfo-midfi.mp3",
        "Jazz Radio": "http://jazz-wr13.ice.infomaniak.ch/jazz-wr13-128.mp3"
    }
    
    radio = StreamingRadio()
    
    print("Available demo stations:")
    for i, (name, url) in enumerate(stations.items(), 1):
        print(f"{i}. {name} {url}")
    
    try:
        choice = int(input("\nSelect station (1-3): ")) - 1
        station_names = list(stations.keys())
        station_urls = list(stations.values())
        
        if 0 <= choice < len(stations):
            selected_name = station_names[choice]
            selected_url = station_urls[choice]
            
            print(f"\n🎧 Playing: {selected_name}")
            radio.play_station_with_ui(selected_url, selected_name)
        else:
            print("Invalid selection")
            
    except (ValueError, KeyboardInterrupt):
        print("Demo cancelled")


# Integration with existing radio functionality
def enhanced_main():
    """Enhanced main function with streaming capabilities"""
    radio = StreamingRadio()
    
    while True:
        print("\n🎵 ENHANCED RADIO PLAYER")
        print("="*30)
        print("1. Browse popular stations")
        print("2. Search by country")
        print("3. Search by genre")
        print("4. Play station (with controls)")
        print("5. Quick play demo")
        print("6. Exit")
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == "1":
            stations = radio.get_popular_stations()
            radio.list_stations(stations)
            
        elif choice == "2":
            country = input("Enter country name: ").strip()
            if country:
                stations = radio.search_stations(country=country)
                radio.list_stations(stations)
            else:
                print("Please enter a valid country name")
                
        elif choice == "3":
            genre = input("Enter genre (pop, rock, jazz, news, etc.): ").strip()
            if genre:
                stations = radio.search_stations(genre=genre)
                radio.list_stations(stations)
            else:
                print("Please enter a valid genre")
        elif choice == "4":
            url = input("Enter station URL: ").strip()
            name = input("Enter station name: ").strip()
            radio.play_station_with_ui(url, name)
        elif choice == "5":
            demo_streaming_radio()
        elif choice == "6":
            break
        else:
            print("Invalid choice")

if __name__ == "__main__":
    enhanced_main()
