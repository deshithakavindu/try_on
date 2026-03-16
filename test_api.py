from gradio_client import Client

client = Client("yisol/IDM-VTON")
print(client.view_api())  # prints all available endpoints and their parameters