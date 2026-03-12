from aiortc import RTCPeerConnection, MediaStreamTrack
from aiortc.contrib.signaling import TcpSocketSignaling
from av import VideoFrame
from datetime import datetime, timedelta
import asyncio
import cv2
import numpy as np


class VideoReceiver:
    def __init__(self):
        self.track = None
    
    async def receive_track(self, track):
        self.track = track
        frame_count = 0
        while True:
            try:
                print("Waiting for frame...")
                frame = await asyncio.wait_for(track.recv(), timeout=5.0)
                frame_count += 1
                print(f"Received frame {frame_count}")

                if isinstance(frame, VideoFrame):
                    print(f"Frame type: VideoFrame, pts: {frame.pts}, time_base: {frame.time_base}")
                    frame = frame.to_ndarray(format = "bgr24")
                elif isinstance(frame, np.ndarray):
                    print(f"Frame type: numpy array")
                else:
                    print(f"Unexpected frame type: {type(frame)}")
                    continue

                #Ajouter le temps au frame
                current_time = datetime.now()
                new_time = current_time - timedelta(seconds = 55)
                timestamp = new_time.strifetime("%Y-%m-%d %H:%M:$S.%f")[:-3]
                cv2.putText(frame, timestamp, (10, frame.shape[0] - 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)
                cv2.imwrite(f"imgs/received_frame_{frame_count}.jpg", frame)
                print(f"Save frame {frame_count} to file")     
                cv2.imshow("Frame", frame)

                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            except asyncio.TimeoutError:
                print("Timeout waiting for frame, continuing...")
            except Exception as e:
                if "Connection" in str(e):
                    break
        print("Exiting track")         

async def stream(connection, signaling, video_reveiver):
    await signaling.connect()

    @connection.on("track")
    def on_track(track):
        if isinstance(track, MediaStreamTrack):
            print(f"Reveiving{track.kind} track")
            asyncio.create_task(video_reveiver.handle_track(track))

    offer = await signaling.receive()
    await connection.setRemoteDescription(offer)

    answer = await connection.createAnswer()
    await connection.setRemoteDescription(answer)

    await signaling.send(connection.localDescription)

async def main():
    signaling = TcpSocketSignaling("localhost", 9999)
    connection = RTCPeerConnection
    
    global video_receiver
    video_receiver = VideoReceiver()


    try:
        await stream(connection, signaling, video_receiver)
    except Exception as e:
        print(f"Error in main: {str(e)}")
    finally:
        print("Closing peer connection")
        await connection.close()

if __name__ == "__main__":
    asyncio.run(main())