#app.py
from flask import Flask, render_template, json, request, redirect, session, jsonify, send_file
from datetime import datetime
from pathlib import Path
import os
import uuid
import zipfile
import csv
import magic
from moviepy.editor import *
from moviepy.video.io.ffmpeg_tools import ffmpeg_extract_subclip
import moviepy
from PIL import Image
Image.LOAD_TRUNCATED_IMAGES = True
import base64
import zlib
import zipfile
import time
from proglog import ProgressBarLogger
import threading
import gc
import shutil

gc.collect()

#app = Flask(__name__)
app = Flask(__name__, template_folder='./templates', static_folder='./static')
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = -1

app.config['UPLOAD_FOLDER'] = './VUploads';
app.config['MAIN_FOLDER'] = './VFinal';

app.secret_key = str(uuid.uuid4())

vfilesadded = {}
completedstatus = 0
tobecompleted = {}
vstarttime = "00:00:00";
vendtime = "00:00:00";
statusfile = [];
threadworkers = [];


@app.route('/')
def main():
    return redirect('/Home')

@app.route('/Home')
def Home():
  return render_template('./videosplit.html')

@app.route('/getFiles', methods=['GET', 'POST'])
def getFiles():
    if request.method == 'POST':
       targetpathfilesjson = os.path.join(app.config['MAIN_FOLDER'],"main.json");
       if (os.path.isfile(targetpathfilesjson)):
           jsonfile = open(targetpathfilesjson,"r+")
           jsondata = jsonfile.read()
           jsonfile.close()
           jsondata = json.loads(jsondata)
           return jsonify(jsondata)
       else:
           jsondata = []
           return jsonify(jsondata)

@app.route('/deleteFile', methods=['GET', 'POST'])
def deleteFile():
    if request.method == 'POST':
       fileid = request.get_json(force=True)["id"]
       targetpathfilesjson = os.path.join(app.config['MAIN_FOLDER'],"main.json")
       jsonfile = open(targetpathfilesjson,"r+")
       jsondata = jsonfile.read()
       pjsondata = json.loads(jsondata)
       try:
          if bool(jsonfile) == True:
             jsonfile.close()
       except Exception:
          pass
       newjson = []
       cdata = 0
       rpath = ""
       for data in pjsondata:
           if  pjsondata[cdata]["id"] == fileid:
               rpath = pjsondata[cdata]["splitpath"].replace("\\","/")
           else:
               ndata = {}
               ndata["name"] = pjsondata[cdata]["name"]
               ndata["files"] = pjsondata[cdata]["files"]
               ndata["id"] = pjsondata[cdata]["id"]
               ndata["splitpath"] = pjsondata[cdata]["splitpath"]
               ndata["splitfiles"] = pjsondata[cdata]["splitfiles"]
               newjson.append(ndata)
           cdata = cdata+1
       nfinal = json.dumps(newjson)
       jsonfile = open(targetpathfilesjson,"w+")
       jsonfile.write(nfinal)
       jsonfile.close()
       if rpath != "":
          rpath = rpath.split("/")
          rpath = rpath[2];
          rpath = os.path.join(app.config['MAIN_FOLDER'], rpath)
          rmdir(Path(rpath))
       jsonreturn = {}
       jsonreturn["name"] = fileid
       jsonreturn["error"] = ""
       jsonreturn["status"] = "Removed"
       return jsonify(jsonreturn)

class BaseThread(threading.Thread):
    def __init__(self, callback=None, callback_args=None, *args, **kwargs):
        target = kwargs.pop('target')
        target_args = kwargs.pop('target_args')
        super(BaseThread, self).__init__(target=self.target_with_callback, *args, **kwargs)
        self.callback = callback
        self.method = target
        self.method_args = target_args
        self.callback_args = callback_args

    def target_with_callback(self):
        self.method(*self.method_args)
        if self.callback is not None:
            self.callback(*self.callback_args)


@app.route('/checkFile', methods=['GET', 'POST'])
def checkFile():
    if request.method == 'POST':
       fileid = request.get_json(force=True)["file"]
       splitpath = request.get_json(force=True)["splitpath"]
       id = request.get_json(force=True)["id"]
       multithread = request.get_json(force=True)["multithread"]
       vfilen = os.path.join(splitpath,fileid)
       global completedstatus
       if os.path.isfile(vfilen) and completedstatus >= 100:
          global tobecompleted
          mime = magic.Magic(mime=True)
          vfilename = mime.from_file(vfilen)
          if vfilename.find('video') != -1:
             completedstatus = 0
             targetpathfilesjson = os.path.join(app.config['MAIN_FOLDER'],"main.json");
             with open(targetpathfilesjson,"r+", encoding='utf-8', errors='ignore') as jsondata:
             #jsondata = jsonfile.read()
                  pjsondata = json.load(jsondata, strict=False)
             try:
               if bool(jsonfile) == True:
                  jsonfile.close()
             except Exception:
               pass
             newjson = [];
             cdata = 0
             for data in pjsondata:
                 ndata = {};
                 ndata["name"] = pjsondata[cdata]["name"]
                 ndata["files"] = pjsondata[cdata]["files"]
                 ndata["id"] = pjsondata[cdata]["id"]
                 ndata["splitpath"] = pjsondata[cdata]["splitpath"]
                 if (pjsondata[cdata]["id"] == id):
                     ndata["splitfiles"] = tobecompleted
                 else:
                     ndata["splitfiles"] = pjsondata[cdata]["splitfiles"]
                 newjson.append(ndata)
                 cdata = cdata+1
             nfinal = json.dumps(newjson)
             jsonfile = open(targetpathfilesjson,"w+")
             jsonfile.write(nfinal)
             jsonfile.close()
             jsonreturn = {}
             jsonreturn["name"] = fileid
             jsonreturn["error"] = ""
             jsonreturn["status"] = "File created"
             jsonreturn["completed"] = completedstatus
             return jsonify(jsonreturn)
          else:
             jsonreturn = {}
             jsonreturn["name"] = fileid
             jsonreturn["error"] = ""
             jsonreturn["status"] = "File not created"
             jsonreturn["completed"] = completedstatus
             return jsonify(jsonreturn)
       else:
          jsonreturn = {}
          jsonreturn["name"] = fileid
          jsonreturn["error"] = ""
          jsonreturn["status"] = "File not created"
          jsonreturn["completed"] = completedstatus
          return jsonify(jsonreturn)


@app.route('/readFiles', methods=['GET', 'POST'])
def readFiles():
    if request.method == 'POST':
       file = request.get_json(force=True)["files"]
       files = file.split("||")
       fileid = request.get_json(force=True)["file"]
       fileid = fileid.split("||")
       vfile = ""
       vcount = 0
       vfiles = ""
       for file in files:
           if bool(file)==False:
              continue
           if os.path.isfile(files[vcount]):
              pass
           else:
              continue
           vfile = open(files[vcount],'rb')
           vdata = vfile.read()
           vfile.close
           ndata = {};
           fdata = base64.b64encode(vdata)
           vfiles += "||99999||"+fileid[vcount]+"||9999||"+str(fdata, "utf-8")
           vcount = vcount+1
       return vfiles

@app.route('/getSplitData', methods=['GET', 'POST'])
def getSplitData():
    if request.method == 'POST':
       id = request.get_json(force=True)["id"]
       files = request.get_json(force=True)["files"];
       global vfilesadded
       vfilesadded = {}
       if bool(files)==False:
          jsonreturn = {}
          jsonreturn["name"] = id
          jsonreturn["files"] = vfilesadded
          jsonreturn["error"] = "No files added"
          return jsonify(jsonreturn)
       files = files.split("||");
       vfile = ""
       foundcsv = False;
       for file in files:
           if bool(file)==False:
              continue
           mime = magic.Magic(mime=True)
           vfilename = mime.from_file(file)
           if vfilename.find('video') != -1:
              vfile = file
       foundcsv = False
       for file in files:
           if bool(file)==False:
              continue
           extension = file.split(".")[2]
           if extension.upper() == "CSV":
              foundcsv = True
       if foundcsv:
          for file in files:
              if bool(file)==False:
                 continue
              extension = file.split(".")[2]
              if extension.upper() == "CSV":
                 fields = []
                 rows = []
                 with open(file, 'r' , encoding="utf8") as csvfile:
                      csvreader = csv.reader(csvfile)
                      fields = next(csvreader)
                      for row in csvreader:
                          rows.append(row)
                 nrow = 0;
                 for row in rows:
                     getvfile(fields,nrow,rows,vfile)
                     nrow = nrow+1
                 jsonreturn = {}
                 jsonreturn["name"] = id
                 jsonreturn["error"] = ""
                 jsonreturn["filestoprocess"] = vfilesadded
                 jsonreturn["status"] = "Done"
                 return jsonify(jsonreturn)
       else:
          jsonreturn = {}
          jsonreturn["name"] = id
          jsonreturn["error"] = "Link file not found"
          jsonreturn["status"] = "Link file not found"
          jsonreturn["filestoprocess"] = {}
          return jsonify(jsonreturn)


@app.route('/splitFiles', methods=['GET', 'POST'])
def splitFiles():
    if request.method == 'POST':
       codecs = {};
       codecs["MOV"] = "libx264";
       codecs["MP4"] = "libx264";
       codecs["AVI"] = "rawvideo";
       codecs["OGV"] = "libvorbis"
       codecs["WEBM"] = "libvpx";
       id = request.get_json(force=True)["id"]
       files = request.get_json(force=True)["files"]
       selectedfile = request.get_json(force=True)["sefile"]
       offsettime = request.get_json(force=True)["offsettime"]
       prerolltime = request.get_json(force=True)["prerolltime"]
       postrolltime = request.get_json(force=True)["postrolltime"]
       symbol = request.get_json(force=True)["symbol"]
       counter = request.get_json(force=True)["counter"]
       ended = request.get_json(force=True)["ended"]
       start = request.get_json(force=True)["vstart"]
       end = request.get_json(force=True)["vend"]
       multithread = request.get_json(force=True)["multithread"]
       global tobecompleted
       tobecompleted = request.get_json(force=True)["tobecompleted"]
       if multithread == 0:
          data = selectedfile["data"]
          fid = selectedfile["id"]
          fields = selectedfile["data"]["genheader"]
          global vfilesadded
          vfilesadded = {}
          splitpath = request.get_json(force=True)["splitpath"]
          if bool(files)==False:
             jsonreturn = {}
             jsonreturn["name"] = id
             jsonreturn["error"] = "No files selected"
             return jsonify(jsonreturn)
          foundcsv = False
          files = files.split("||");
          fileid = ""
          vfile = ""
          for file in files:
              if bool(file)==False:
                 continue
              mime = magic.Magic(mime=True)
              vfilename = mime.from_file(file)
              if vfilename.find('video') != -1:
                 vfile = file
          if bool(vfile)==False:
             jsonreturn = {}
             jsonreturn["name"] = id
             jsonreturn["error"] = "No files selected"
             return jsonify(jsonreturn)
          mp = moviepy.editor
          video=mp.VideoFileClip(vfile)
          maxduration = video.duration;
          video.close()
          del video
          gc.collect()
          outofrange = 0
          countera = 0
          startTime = data["vst"]
          endTime = data["vent"]
          startTime = startTime.split(":")
          endTime = endTime.split(":")
          stTime = 0;
          stTime = int(startTime[0]) * 60 * 60
          stTime = stTime + int(startTime[1]) * 60
          stTime = stTime + int(startTime[2])
          enTime = 0;
          enTime = int(endTime[0]) * 60 * 60
          enTime = enTime + int(endTime[1]) * 60
          enTime = enTime + int(endTime[2])
          print("Original Start Time - "+str(stTime))
          print("Original End Time - "+str(stTime))
          print("Symbol - "+symbol)
          print("Preroll - "+prerolltime)
          print("Postroll - "+postrolltime)
          print("offset - "+offsettime)
          if bool(prerolltime) == True:
             if counter == 0:
                prerollTime =  prerolltime.split(":")
                stTime = stTime - int(prerollTime[0]) * 60 * 60
                stTime = stTime - int(prerollTime[1]) * 60
                stTime = stTime - int(prerollTime[2])
          if bool(postrolltime) == True:
             if ended == 1:
                postrollTime =  postrolltime.split(":")
                enTime = enTime + int(postrollTime[0]) * 60 * 60
                enTime = enTime + int(postrollTime[1]) * 60
                enTime = enTime + int(postrollTime[2])
          if bool(offsettime) == True:
             offsetTime =  offsettime.split(":")
             if symbol == "+":
                stTime = stTime + int(offsetTime[0]) * 60 * 60
                stTime = stTime + int(offsetTime[1]) * 60
                stTime = stTime + int(offsetTime[2])
                enTime = enTime + int(offsetTime[0]) * 60 * 60
                enTime = enTime + int(offsetTime[1]) * 6
                enTime = enTime + int(offsetTime[2])
             if symbol == "-":
                stTime = stTime - int(offsetTime[0]) * 60 * 60
