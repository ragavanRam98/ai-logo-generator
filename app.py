import os

from flask import Flask, request, render_template
import tensorflow as tf
import numpy as np
from model.stylegan_two import StyleGAN
import string
import random
app = Flask(__name__)
from flask_cors import CORS, cross_origin
from flask import Flask, request, jsonify
import requests
import json
app = Flask(__name__)
cors = CORS(app)
app.config['CORS_HEADERS'] = 'Content-Type'

app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
img_size = 64
latent_size = 64
n_images = 4
# Loading model
app.predictor = StyleGAN()
app.predictor.load(0)
currentworkingdirectory = r"D:\LOGO GENERATION\Conditional-Logo-Generation-with-StyleGAN2-master\Conditional-Logo-Generation-with-StyleGAN2-master\\"
# Creating latents inputs
app.base_latent = np.random.normal(size=(1,latent_size))
app.latents = np.random.normal(loc=app.base_latent,scale=0.2,size=(n_images,1,latent_size))
# Creating styles inputs
app.base_style = np.random.normal(size=(1,latent_size))
app.styles = np.random.normal(loc=app.base_style,scale=0.5,size=(n_images,1,latent_size))


def checkValidRequest(userToken, serviceKey, emaiId):
    if (userToken == None or serviceKey == None or emaiId == None):
        return False

    url = "http://localhost:3000/services/checkAccessibility"
    payload = json.dumps({
        "emailId": emaiId,
        "apiKey": serviceKey
    })
    authorizationTok = userToken
    print("authorizationTok", authorizationTok)
    print("serviceKey", serviceKey)
    print("emaiId", emaiId)
    headers = {
        'Authorization': authorizationTok,
        'apiKey': serviceKey,
        'Content-Type': 'application/json'
    }
    print(headers)
    response = requests.request("POST", url, headers=headers, data=payload)
    print(response.text)
    if "You Api key is valid" in response.text:
        print("true")
        return True
    return False




@app.route('/', methods=['POST', 'GET'])
def index():
    respValues = {
        "pattern": "",
        "color": "",
        "label": 0,
        "noise": 0.5,
        "generatedImage": "",
        "ImagePatterns": [],
        "ImageColors": []
    }
    if request.method == 'POST':
        values = request.form

        respValues['pattern']=values.get("pattern")
        respValues['color'] = values.get("color")
        if values.get("pattern") is not None:
            if values.get("pattern")=="rand":
                app.latents = np.random.normal(size=(n_images,1,latent_size))
            elif values.get("pattern")=="autre":
                app.latents = np.random.normal(loc=app.base_latent,scale=0.2,size=(n_images,1,latent_size))
            elif int(values.get("pattern")) in range(n_images):
                app.base_latent = app.latents[int(values.get("pattern"))]
                app.latents = np.random.normal(loc=app.base_latent,scale=0.2,size=(n_images,1,latent_size))
        elif values.get("color") is not None:
            if values.get("color")=="rand":
                app.styles = np.random.normal(size=(n_images,1,latent_size))
            elif values.get("color")=="autre":
                app.styles = np.random.normal(loc=app.base_latent,scale=0.5,size=(n_images,1,latent_size))
            elif int(values.get("color")) in range(n_images):
                app.base_style = app.styles[int(values.get("color"))]
                app.styles = np.random.normal(loc=app.base_style,scale=0.5,size=(n_images,1,latent_size))
    else:
        values = {}
        values["label"] = 0
        values["noise"] = 0.5

    label = int(values.get("label"))
    noise = float(values.get("noise"))
    respValues['label'] = int(values.get("label"))
    respValues['noise'] = float(values.get("noise"))
    pattern = []
    colors = []
    respValues["generatedImage"] = app.predictor.generateImage(app.base_latent,label,np.ones((1, img_size, img_size, 1))*noise,app.base_style,"static/image/image.jpg")
    app.predictor.generateImage(app.base_latent, label,np.ones((1, img_size, img_size, 1)) * noise, app.base_style,"static/image/image.jpg")
    for i in range(app.latents.shape[0]):
        pattern.append(app.predictor.generateImage(app.latents[i],label,np.ones((1, img_size, img_size, 1))*noise,app.base_style,"static/image/logo/pattern/i"+str(i)+".jpg"))
    respValues['ImagePatterns'] = pattern
    for i in range(app.styles.shape[0]):
        colors.append(app.predictor.generateImage(app.base_latent,label,np.ones((1, img_size, img_size, 1))*noise,app.styles[i],"static/image/logo/color/i"+str(i)+".jpg"))
    respValues['ImageColors'] = colors
    return render_template('index.html', val=respValues)

@app.route('/api',methods=['POST','GET'])
def api():
    print(request.json)
    request_body = request.json
    requestHeade = request.headers
    emailId = request.headers['emailId']
    username = ""
    if str(emailId)!="":
        username = emailId.split("@")[0]
    if "Authorization" not in request.headers or "AiServiceKey" not in request.headers:
        return json.dumps({'Error': "Headers Missing"}), 401, {'ContentType': 'application/json'}

    validRequest = checkValidRequest(request.headers['Authorization'], request.headers['AiServiceKey'],
                                     request.headers['emailId'])
    if not validRequest:
        return json.dumps({'result': "un authorized"}), 401, {'ContentType': 'application/json'}

    if not os.path.isdir(currentworkingdirectory+"static\\image\\"+username):
        os.mkdir(currentworkingdirectory+"static\\image\\"+username)
    if not os.path.isdir(currentworkingdirectory+"static\\image\\"+username+"\\logo"):
        os.mkdir(currentworkingdirectory+"static\\image\\"+username+"\\logo")
    if not os.path.isdir(currentworkingdirectory+"static\\image\\"+username+"\\logo\\color\\"):
        os.mkdir(currentworkingdirectory+"static\\image\\"+username+"\\logo\\color\\")
    if not os.path.isdir(currentworkingdirectory+"static\\image\\"+username+"\\logo\\pattern\\"):
        os.mkdir(currentworkingdirectory+"static\\image\\"+username+"\\logo\\pattern\\")
    respValues = {
        "pattern": "",
        "color": "",
        "label": 0,
        "noise": 0.5,
        "generatedImage": "",
        "ImagePatterns": [],
        "ImageColors": []
    }
    if request.method == 'POST':
        values = request.form

        respValues['pattern'] = values.get("pattern")
        respValues['color'] = values.get("color")
        if values.get("pattern") is not None:
            if values.get("pattern") == "rand":
                app.latents = np.random.normal(size=(n_images, 1, latent_size))
            elif values.get("pattern") == "autre":
                app.latents = np.random.normal(loc=app.base_latent, scale=0.2, size=(n_images, 1, latent_size))
            elif int(values.get("pattern")) in range(n_images):
                app.base_latent = app.latents[int(values.get("pattern"))]
                app.latents = np.random.normal(loc=app.base_latent, scale=0.2, size=(n_images, 1, latent_size))
        elif values.get("color") is not None:
            if values.get("color") == "rand":
                app.styles = np.random.normal(size=(n_images, 1, latent_size))
            elif values.get("color") == "autre":
                app.styles = np.random.normal(loc=app.base_latent, scale=0.5, size=(n_images, 1, latent_size))
            elif int(values.get("color")) in range(n_images):
                app.base_style = app.styles[int(values.get("color"))]
                app.styles = np.random.normal(loc=app.base_style, scale=0.5, size=(n_images, 1, latent_size))
    else:
        values = {}
        values["label"] = 0
        values["noise"] = 0.5
    N = 7
    label = int(values.get("label"))
    noise = float(values.get("noise"))
    respValues['label'] = int(values.get("label"))
    respValues['noise'] = float(values.get("noise"))
    pattern = []
    colors = []
    randImgName = ''.join(random.choices(string.ascii_uppercase +
                                 string.digits, k=N))+".jpg"

    respValues["generatedImage"] = app.predictor.generateImage(app.base_latent, label,
                                                               np.ones((1, img_size, img_size, 1)) * noise,
                                                               app.base_style, "static\\image\\"+username+"\\"+randImgName)
    app.predictor.generateImage(app.base_latent, label, np.ones((1, img_size, img_size, 1)) * noise, app.base_style,
                                "static\\image\\"+username+"\\"+"image.jpg")
    for i in range(app.latents.shape[0]):
        randImgName = ''.join(random.choices(string.ascii_uppercase +
                                             string.digits, k=N)) + ".jpg"
        pattern.append(app.predictor.generateImage(app.latents[i], label, np.ones((1, img_size, img_size, 1)) * noise,
                                                   app.base_style, "static\\image\\"+username+"\\logo\\pattern\\"+randImgName))
    respValues['ImagePatterns'] = pattern
    for i in range(app.styles.shape[0]):
        randImgName = ''.join(random.choices(string.ascii_uppercase +
                                             string.digits, k=N)) + ".jpg"
        colors.append(app.predictor.generateImage(app.base_latent, label, np.ones((1, img_size, img_size, 1)) * noise,
                                                  app.styles[i], "static\image\\"+username+"\logo\color\\"+randImgName))
    respValues['ImageColors'] = colors
    return respValues
    return render_template('index.html', val=respValues)
if __name__ == "__main__":
    app.run(debug=True,use_reloader=False)

