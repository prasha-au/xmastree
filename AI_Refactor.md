# The Great Christmas Tree Migration 🎄

## From Raspberry Pi to ESP8266: A MicroPython Adventure

What started as a simple question about ESP8266 flash memory turned into a complete port of our beloved Christmas tree controller from Node.js/TypeScript to MicroPython. Spoiler: 4MB is plenty when you're not running a JavaScript runtime.

### The Journey

We tackled this beast in phases:
- **Hardware mapping** - Documented the original Raspberry Pi GPIO pins and mapped them to ESP8266-safe pins (because who wants boot loops from GPIO15?)
- **WiFi & MQTT** - Got the basic connectivity sorted with retry logic and hard resets (because microcontrollers love getting stuck)
- **Lighting scenes** - Ported twinkle and pulse patterns using memory-efficient iterators instead of pre-allocated frame arrays
- **Homenode integration** - Wired up the MQTT protocol to play nice with the existing automation system
- **Static mode** - Added a simple "just stay on" mode for easier testing and validation

### The Bugs That Made Us Stronger

**Speed and brightness doing absolutely nothing** - Turns out hardcoded minimum brightness values (30% for star, 1% for strings) made it feel like the sliders were broken. Fixed by making everything proportional. Also discovered we weren't specifying min/max ranges for the sliders, so who knows what the UI was sending.

**Division by zero at high speeds** - When speed cranks up to 100, the total duration drops to 200ms, which can create frame counts of 1. Dividing by `frame_count - 1` becomes dividing by zero. Oops. Added `max(1, ...)` guards and minimum frame counts everywhere.

**Brightness inversion in pulse mode** - If brightness was set below 5, the max became less than the min (because min was hardcoded to 5). This broke the brightness calculations spectacularly. Now min is always 5% of the max.

**Pattern changes resetting everything** - Actually wasn't a bug in our code! Just needed to verify the state management was working correctly. Spoiler: it was.

### The Cleanup

Removed all the Node.js baggage from `.gitignore` and stripped out every docstring that just repeated what the code obviously does. Because seriously, we don't need a comment explaining that `turn_off()` turns things off.

### Final Stats

- **Lines of code**: A fraction of the original TypeScript version
- **Memory usage**: Fits comfortably in 36KB of RAM
- **Boot time**: Fast enough that you can see logs with a 2-second delay
- **Number of times we had to add `max(1, ...)` to prevent crashes**: Too many

Now the tree blinks in all its glory, controlled via MQTT, running on a $3 microcontroller. Christmas magic achieved. ✨
