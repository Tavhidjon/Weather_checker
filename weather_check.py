import requests
import json
import sys
from colorama import Fore, Style, init

init(autoreset=True)

class WeatherApp:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"
    
    def get_weather(self, city_name):
        """Fetch weather data for the given city"""
        params = {
            'q': city_name,
            'appid': self.api_key,
            'units': 'metric' 
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status() 
            return response.json()
        except requests.exceptions.RequestException as e:
            self.handle_request_error(e)
            return None
    
    def handle_request_error(self, error):
        """Handle different types of request errors"""
        if isinstance(error, requests.exceptions.ConnectionError):
            print(f"{Fore.RED}Error: Unable to connect to the API. Please check your internet connection.")
        elif isinstance(error, requests.exceptions.Timeout):
            print(f"{Fore.RED}Error: Request timed out. Please try again.")
        elif isinstance(error, requests.exceptions.HTTPError):
            if error.response.status_code == 401:
                print(f"{Fore.RED}Error: Invalid API key. Please check your OpenWeatherMap API key.")
            elif error.response.status_code == 404:
                print(f"{Fore.RED}Error: City not found. Please check the city name and try again.")
            else:
                print(f"{Fore.RED}Error: HTTP error occurred: {error.response.status_code}")
        else:
            print(f"{Fore.RED}Error: An unexpected error occurred: {str(error)}")
    
    def parse_weather_data(self, data):
        """Parse and extract relevant weather information"""
        if not data:
            return None
        
        try:
            weather_info = {
                'city': data['name'],
                'country': data['sys']['country'],
                'temperature': data['main']['temp'],
                'feels_like': data['main']['feels_like'],
                'condition': data['weather'][0]['main'],
                'description': data['weather'][0]['description'].title(),
                'humidity': data['main']['humidity'],
                'wind_speed': data['wind']['speed'],
                'pressure': data['main']['pressure']
            }
            return weather_info
        except KeyError as e:
            print(f"{Fore.RED}Error: Unexpected API response format. Missing key: {e}")
            return None
    
    def display_weather(self, weather_info):
        """Display weather information in a formatted way"""
        if not weather_info:
            return
        
        print(f"\n{Fore.CYAN}{'='*50}")
        print(f"{Fore.YELLOW}🌤️  WEATHER REPORT FOR {weather_info['city'].upper()}, {weather_info['country']}")
        print(f"{Fore.CYAN}{'='*50}")
        
        temp_color = Fore.BLUE if weather_info['temperature'] < 10 else Fore.YELLOW if weather_info['temperature'] < 25 else Fore.RED
        print(f"{Fore.WHITE}Temperature: {temp_color}{weather_info['temperature']:.1f}°C")
        print(f"{Fore.WHITE}Feels like:  {temp_color}{weather_info['feels_like']:.1f}°C")
        
        condition_emoji = self.get_weather_emoji(weather_info['condition'])
        print(f"{Fore.WHITE}Condition:   {Fore.GREEN}{condition_emoji} {weather_info['description']}")
        
        print(f"{Fore.WHITE}Humidity:    {Fore.BLUE}{weather_info['humidity']}%")
        print(f"{Fore.WHITE}Wind Speed:  {Fore.CYAN}{weather_info['wind_speed']} m/s")
        print(f"{Fore.WHITE}Pressure:    {Fore.MAGENTA}{weather_info['pressure']} hPa")
        print(f"{Fore.CYAN}{'='*50}{Style.RESET_ALL}\n")
    
    def get_weather_emoji(self, condition):
        """Return appropriate emoji for weather condition"""
        emoji_map = {
            'Clear': '☀️',
            'Clouds': '☁️',
            'Rain': '🌧️',
            'Drizzle': '🌦️',
            'Thunderstorm': '⛈️',
            'Snow': '❄️',
            'Mist': '🌫️',
            'Fog': '🌁',
            'Haze': '🌫️'
        }
        return emoji_map.get(condition, '🌤️')
    
    def run(self):
        """Main application loop"""
        print(f"{Fore.GREEN}🌤️  Welcome to the Weather App! 🌤️")
        print(f"{Fore.YELLOW}Get current weather information for any city worldwide.")
        
        while True:
            try:
                print(f"\n{Fore.WHITE}Enter a city name (or 'quit' to exit): ")
                city_name = input(f"{Fore.CYAN}>>> {Style.RESET_ALL}").strip()
                
                if city_name.lower() in ['quit', 'exit', 'q']:
                    print(f"{Fore.GREEN}Thank you for using the Weather App! Goodbye! 👋")
                    break
                
                if not city_name:
                    print(f"{Fore.YELLOW}Please enter a city name.")
                    continue
                
                print(f"{Fore.BLUE}Fetching weather data for {city_name}...")
                
                data = self.get_weather(city_name)
                if data and data.get('cod') != 200:
                    if data.get('message') == 'city not found':
                        print(f"{Fore.RED}Error: City '{city_name}' not found. Please check the spelling.")
                    else:
                        print(f"{Fore.RED}Error: {data.get('message', 'Unknown error')}")
                    continue
                
                weather_info = self.parse_weather_data(data)
                if weather_info:
                    self.display_weather(weather_info)
                
            except KeyboardInterrupt:
                print(f"\n{Fore.GREEN}\nThank you for using the Weather App! Goodbye! 👋")
                break
            except Exception as e:
                print(f"{Fore.RED}An unexpected error occurred: {str(e)}")

def main():
    API_KEY = "YOUR_API_KEY_HERE" 
    
    if API_KEY == "YOUR_API_KEY_HERE":
        print(f"{Fore.RED}Error: Please replace 'YOUR_API_KEY_HERE' with your actual OpenWeatherMap API key.")
        print(f"{Fore.YELLOW}Get a free API key from: https://home.openweathermap.org/api_keys")
        sys.exit(1)
    
    app = WeatherApp(API_KEY)
    app.run()

if __name__ == "__main__":
    main()