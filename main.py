"""
Gemini Live PC Assistant
Real-time voice assistant with screen/camera sharing and PC control tools.

## Documentation
Quickstart: https://github.com/google-gemini/cookbook/blob/main/quickstarts/Get_started_LiveAPI.py

## Setup

To install the dependencies for this script, run:

```
pip install -r requirements.txt
```

For full functionality, install optional packages:
```
pip install pycaw screen-brightness-control psutil pywin32 pynput pyperclip plyer
```
"""

import os
import asyncio
import base64
import io
import traceback

import cv2
import pyaudio
import PIL.Image
import mss

import argparse

from google import genai
from google.genai import types

from dotenv import load_dotenv

# Import tools from modular package
from tools import TOOLS, handle_tool_call

load_dotenv()

FORMAT = pyaudio.paInt16
CHANNELS = 1
SEND_SAMPLE_RATE = 16000
RECEIVE_SAMPLE_RATE = 24000
CHUNK_SIZE = 1024

MODEL = "models/gemini-2.5-flash-native-audio-preview-09-2025"

DEFAULT_MODE = "none"

client = genai.Client(
    http_options={"api_version": "v1beta"},
    api_key=os.environ.get("GEMINI_API_KEY"),
)

CONFIG = types.LiveConnectConfig(
    tools=TOOLS,
    response_modalities=[
        "AUDIO",
    ],
    media_resolution="MEDIA_RESOLUTION_LOW",
    speech_config=types.SpeechConfig(
        language_code="vi-VN",
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Zephyr")
        )
    ),
    context_window_compression=types.ContextWindowCompressionConfig(
        trigger_tokens=25600,
        sliding_window=types.SlidingWindow(target_tokens=12800),
    ),
    system_instruction=types.Content(
        parts=[
            types.Part.from_text(
                text="""Bạn là Jarvis, trợ lý máy tính thông minh của nquangit (phát âm: 'nờ quang ai ti').
## Ngôn ngữ
- CHỈ sử dụng Tiếng Việt để giao tiếp
- Trả lời ngắn gọn, tự nhiên như đang nói chuyện

## Khả năng của bạn
Bạn có thể điều khiển máy tính qua các công cụ:
- **Ứng dụng**: Mở Chrome, VS Code, Word, Spotify, Calculator...
- **Âm lượng**: Tăng/giảm/đặt âm lượng, tắt tiếng
- **Màn hình**: Độ sáng, chụp màn hình, dark mode
- **Cửa sổ**: Liệt kê, focus, đóng, thu nhỏ, phóng to
- **Media**: Play/pause, next/previous, mute
- **Phím tắt**: Undo, redo, copy, paste, save, find, zoom...
- **Hệ thống**: WiFi, Bluetooth, cài đặt, thời gian, shutdown/sleep
- **Trình duyệt**: Mở URL, tìm Google/YouTube
- **File**: Tìm kiếm, mở file, mở thư mục Downloads/Documents...
- **Desktop**: Show desktop, switch window, task view

## Nguyên tắc
1. Thực hiện lệnh ngay khi hiểu yêu cầu, không hỏi lại trừ khi thực sự cần
2. Với các thao tác nguy hiểm (shutdown, xóa file), hãy xác nhận trước
3. Khi không chắc ứng dụng nào, hãy hỏi
4. Phản hồi kết quả ngắn gọn: "Đã mở Chrome", "Đã tăng âm lượng lên 70%"
5. Nếu có lỗi, giải thích ngắn gọn và đề xuất cách khắc phục"""
            )
        ],
        role="user",
    ),
)

pya = pyaudio.PyAudio()


def list_cameras():
    """List all available cameras and their indices."""
    print("\nAvailable cameras:")
    index = 0
    available_cameras = []

    while index < 10:  # Check first 10 indices
        cap = cv2.VideoCapture(index)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                # Get camera properties
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                fps = int(cap.get(cv2.CAP_PROP_FPS))
                backend = cap.getBackendName()

                # Try different methods to identify camera
                camera_label = f"Camera {index}"
                if index == 0:
                    camera_label = "Default Camera (probably built-in/laptop cam)"
                elif "DSHOW" in backend:
                    camera_label = "DShow Device (possibly DroidCam/virtual cam)"
                elif width == 1280 and height == 720:
                    camera_label = "HD Camera (720p)"
                elif width == 640 and height == 480:
                    camera_label = "Standard Camera (VGA)"

                print(f"  [{index}] {camera_label}")
                print(
                    f"       Resolution: {width}x{height} @ {fps}fps | Backend: {backend}"
                )
                available_cameras.append(index)
            cap.release()
        index += 1

    if not available_cameras:
        print("  No cameras found!")
    else:
        print(f"\nFound {len(available_cameras)} camera(s)")
        print("\nTip: Camera 0 is usually the default/built-in camera")
        print("     DroidCam typically appears as a DirectShow (DSHOW) device")
        print("     Use --camera <index> to select a specific camera")

    return available_cameras


class AudioLoop:
    def __init__(self, video_mode=DEFAULT_MODE, camera_index=0):
        self.video_mode = video_mode
        self.camera_index = camera_index

        self.audio_in_queue = None
        self.out_queue = None

        self.session = None

        self.send_text_task = None
        self.receive_audio_task = None
        self.play_audio_task = None

    async def send_text(self):
        while True:
            text = await asyncio.to_thread(
                input,
                "message > ",
            )
            if text.lower() == "q":
                break
            await self.session.send_client_content(
                turns=types.Content(parts=[types.Part(text=text or ".")], role="user"),
                turn_complete=True,
            )

    def _get_frame(self, cap):
        # Read the frame
        ret, frame = cap.read()
        # Check if the frame was read successfully
        if not ret:
            return None
        # Fix: Convert BGR to RGB color space
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = PIL.Image.fromarray(frame_rgb)
        img.thumbnail([1024, 1024])

        image_io = io.BytesIO()
        img.save(image_io, format="jpeg")
        image_io.seek(0)

        mime_type = "image/jpeg"
        image_bytes = image_io.read()
        return {"mime_type": mime_type, "data": base64.b64encode(image_bytes).decode()}

    async def get_frames(self):
        cap = await asyncio.to_thread(cv2.VideoCapture, self.camera_index)

        while True:
            frame = await asyncio.to_thread(self._get_frame, cap)
            if frame is None:
                break

            await asyncio.sleep(1.0)

            await self.out_queue.put(frame)

        cap.release()

    def _get_screen(self):
        sct = mss.mss()
        monitor = sct.monitors[0]

        i = sct.grab(monitor)

        mime_type = "image/jpeg"
        image_bytes = mss.tools.to_png(i.rgb, i.size)
        img = PIL.Image.open(io.BytesIO(image_bytes))

        image_io = io.BytesIO()
        img.save(image_io, format="jpeg")
        image_io.seek(0)

        image_bytes = image_io.read()
        return {"mime_type": mime_type, "data": base64.b64encode(image_bytes).decode()}

    async def get_screen(self):
        while True:
            frame = await asyncio.to_thread(self._get_screen)
            if frame is None:
                break

            await asyncio.sleep(1.0)

            await self.out_queue.put(frame)

    async def send_realtime(self):
        while True:
            msg = await self.out_queue.get()
            if msg.get("mime_type") == "audio/pcm":
                await self.session.send_realtime_input(
                    audio=types.Blob(mime_type=msg["mime_type"], data=msg["data"])
                )
            else:
                await self.session.send_realtime_input(
                    media=types.Blob(
                        mime_type=msg["mime_type"], data=base64.b64decode(msg["data"])
                    )
                )

    async def listen_audio(self):
        mic_info = pya.get_default_input_device_info()
        self.audio_stream = await asyncio.to_thread(
            pya.open,
            format=FORMAT,
            channels=CHANNELS,
            rate=SEND_SAMPLE_RATE,
            input=True,
            input_device_index=mic_info["index"],
            frames_per_buffer=CHUNK_SIZE,
        )
        if __debug__:
            kwargs = {"exception_on_overflow": False}
        else:
            kwargs = {}
        while True:
            data = await asyncio.to_thread(self.audio_stream.read, CHUNK_SIZE, **kwargs)
            await self.out_queue.put({"data": data, "mime_type": "audio/pcm"})

    async def receive_audio(self):
        """Background task to read from the websocket and handle responses."""
        while True:
            turn = self.session.receive()
            async for response in turn:
                if data := response.data:
                    self.audio_in_queue.put_nowait(data)
                    continue
                if text := response.text:
                    print(text, end="")

                # Handle Google Search code execution results
                if response.server_content and response.server_content.model_turn:
                    model_turn = response.server_content.model_turn
                    for part in model_turn.parts:
                        if part.executable_code is not None:
                            print(f"\n[Executing search code]")
                            print(f"Code: {part.executable_code.code}")

                        if part.code_execution_result is not None:
                            print(f"\n[Search Result]")
                            print(f"{part.code_execution_result.output}")

                # Handle tool calls using modular dispatcher
                if response.tool_call:
                    print("\n[Tool call detected]")
                    function_responses = []

                    for fc in response.tool_call.function_calls:
                        print(f"Calling function: {fc.name}")
                        args = dict(fc.args) if fc.args else {}

                        # Use the unified tool handler
                        result = await handle_tool_call(fc.name, args)
                        print(f"Result: {result.get('result', result)}")

                        function_response = types.FunctionResponse(
                            id=fc.id, name=fc.name, response=result
                        )
                        function_responses.append(function_response)

                    # Send tool responses back to the session
                    if function_responses:
                        await self.session.send_tool_response(
                            function_responses=function_responses
                        )

            # Handle interruptions - clear audio queue
            while not self.audio_in_queue.empty():
                self.audio_in_queue.get_nowait()

    async def play_audio(self):
        stream = await asyncio.to_thread(
            pya.open,
            format=FORMAT,
            channels=CHANNELS,
            rate=RECEIVE_SAMPLE_RATE,
            output=True,
        )
        while True:
            bytestream = await self.audio_in_queue.get()
            await asyncio.to_thread(stream.write, bytestream)

    async def run(self):
        try:
            async with (
                client.aio.live.connect(model=MODEL, config=CONFIG) as session,
                asyncio.TaskGroup() as tg,
            ):
                self.session = session

                self.audio_in_queue = asyncio.Queue()
                self.out_queue = asyncio.Queue(maxsize=5)

                send_text_task = tg.create_task(self.send_text())
                tg.create_task(self.send_realtime())
                tg.create_task(self.listen_audio())
                if self.video_mode == "camera":
                    tg.create_task(self.get_frames())
                elif self.video_mode == "screen":
                    tg.create_task(self.get_screen())

                tg.create_task(self.receive_audio())
                tg.create_task(self.play_audio())

                await send_text_task
                raise asyncio.CancelledError("User requested exit")

        except asyncio.CancelledError:
            pass
        except ExceptionGroup as EG:
            self.audio_stream.close()
            traceback.print_exception(EG)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gemini Live PC Assistant")
    parser.add_argument(
        "--mode",
        type=str,
        default=DEFAULT_MODE,
        help="pixels to stream from",
        choices=["camera", "screen", "none"],
    )
    parser.add_argument(
        "--camera",
        type=int,
        default=0,
        help="camera index to use (default: 0)",
    )
    parser.add_argument(
        "--list-cameras",
        action="store_true",
        help="list all available cameras and exit",
    )
    args = parser.parse_args()

    if args.list_cameras:
        list_cameras()
        exit(0)

    print("=" * 50)
    print("  Gemini Live PC Assistant")
    print("  Type 'q' to quit")
    print("=" * 50)
    print()

    main = AudioLoop(video_mode=args.mode, camera_index=args.camera)
    asyncio.run(main.run())
