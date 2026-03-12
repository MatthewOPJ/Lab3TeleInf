from aiortc import VideoStreamTrack
from aiortc import RTCPeerConnection, RTCSessionDescription
from aiortc.contrib.signaling import TcpSocketSignaling
import asyncio
import cv2

class WebCamVideoStreamTrack(VideoStreamTrack):
    def __init__(self, camera_id):
        super().__init__()
        self.web_cam = cv2.VideoCapture(camera_id)
        if not self.web_cam.is_opened():
            print ("Camera not working")

    async def recv(self):
        valid,video_frame = self.web_cam.read()
        if not valid: 
            return None
        else:      
            return video_frame


from aiortc import RTCPeerConnection
from aiortc.contrib.signaling import TcpSocketSignaling

async def setup_and_run_server(server_ip, server_port, webcam_id):
    signaling = TcpSocketSignaling(server_ip, server_port)
    connection = RTCPeerConnection()
    video_streamer = WebCamVideoStreamTrack(webcam_id)

    try:
        await signaling.connect()

        offer = await connection.createOffer()
        await connection.SetLocalDescription(offer)
        await signaling.send(connection.localDescription)

        while True:
            obj = await signaling.reveive()
            if isinstance(obj, RTCSessionDescription):
                await connection.setRemoteDescription(obj)
                print("Remote description set")
            elif obj is None:
                print("Signaling ended")
                break
        print("Closing connection")
    finally:
        await connection.close()

async def main():
    ip_address = "xxx.xxx.xx.xx"
    port = 9999
    camera_id = 0
    await setup_and_run_server(ip_address, port, camera_id)

if __name__ == "__main__":
    asyncio.run(main())

