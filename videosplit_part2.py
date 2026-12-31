        if header.upper() == "ORDER NUMBER":
           fileid = fileid + "_" + rows[nrow][headercount]
        if header.upper() == "QUEUE NUMBER":
           fileid = fileid + "_" + rows[nrow][headercount]
        if header.upper() == "STARTED FULFILLMENT(TIME ELAPSED)":
           vst = rows[nrow][headercount]
           if (bool(vstarttime) == False):
               vstarttime = rows[nrow][headercount]
        if header.upper() == "ENDED FULFILLMENT(TIME ELAPSED)":
           vent = rows[nrow][headercount]
           if bool(rows[nrow][headercount]) == True:
              vendtime = rows[nrow][headercount]
        if header.upper() == "STARTED FULFILLMENT (TIME ELAPSED)":
           vst = rows[nrow][headercount]
           if (bool(vstarttime) == False):
               vstarttime = rows[nrow][headercount]
        if header.upper() == "ENDED FULFILLMENT (TIME ELAPSED)":
           vent = rows[nrow][headercount]
           if bool(rows[nrow][headercount]) == True:
              vendtime = rows[nrow][headercount]
        if header.upper() == "STARTED (ELAPSED)":
           vst = rows[nrow][headercount]
           if (bool(vstarttime) == False):
               vstarttime = rows[nrow][headercount]
        if header.upper() == "ENDED (ELAPSED)":
           vent = rows[nrow][headercount]
           if bool(rows[nrow][headercount]) == True:
              vendtime = rows[nrow][headercount]
        headercount = headercount+1
    jsondt = {}
    headercount = 0
    for header in fields:
        jsondt[header] = rows[nrow][headercount];
        headercount = headercount + 1
    jsondt["genheader"] = fields
    jsondt["timestart"] = vstarttime
    jsondt["timeend"] = vendtime
    jsondt["vst"] = vst
    jsondt["vent"] = vent
    fileid = fileid[1:len(fileid)]
    vextension = vfile.split(".")[2]
    vfilenfinal = fileid + "." + vextension
    cfilenfinal = vfilenfinal
    vfilesadded[str(nrow) + "-" + cfilenfinal] = jsondt

def videoprocessmulti(fields,ended,counter,vdata,vfile,splitpath,codecs,fileid,id,symbol,offsettime,prerolltime,postrolltime,start,end,countera):
    fileid = fileid.split(".")[0]
    global vfilesadded
    headercount = 0
    startTime = "00:00:00"
    endTime = "00:00:00"
    header1 = ""
    header2 = ""
    for header in fields:
        if header.upper() == "STARTED (ELAPSED)":
           header1 = header
        if header.upper() == "ENDED (ELAPSED)":
           header2 = header
        if header.upper() == "STARTED FULFILLMENT (ELAPSED)":
           header1 = header
        if header.upper() == "ENDED FULFILLMENT (ELAPSED)":
           header2 = header
        if header.upper() == "STARTED FULFILLMENT (TIME ELAPSED)":
           header1 = header
        if header.upper() == "ENDED FULFILLMENT (TIME ELAPSED)":
           header2 = header
        if header.upper() == "STARTED FULFILLMENT(TIME ELAPSED)":
           header1 = header
        if header.upper() == "ENDED FULFILLMENT(TIME ELAPSED)":
           header2 = header
        headercount = headercount + 1
    startTime = vdata[header1]
    endTime = vdata[header2]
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
       if (counter == 0 and countera == 0):
           prerollTime =  prerolltime.split(":")
           stTime = stTime - int(prerollTime[0]) * 60 * 60
           stTime = stTime - int(prerollTime[1]) * 60
           stTime = stTime - int(prerollTime[2])
    if bool(postrolltime) == True:
       if (ended == 1):
           postrollTime =  postrolltime.split(":")
           enTime = enTime + int(postrollTime[0]) * 60 * 60
           enTime = enTime + int(postrollTime[1]) * 60
           enTime = enTime + int(postrollTime[2])
    if bool(offsettime) == True:
       offsetTime =  offsettime.split(":")
       if (symbol == "+"):
           stTime = stTime + int(offsetTime[0]) * 60 * 60
           stTime = stTime + int(offsetTime[1]) * 60
           stTime = stTime + int(offsetTime[2])
           enTime = enTime + int(offsetTime[0]) * 60 * 60
           enTime = enTime + int(offsetTime[1]) * 60
           enTime = enTime + int(offsetTime[2])
       if (symbol == "-"):
           stTime = stTime - int(offsetTime[0]) * 60 * 60
           stTime = stTime - int(offsetTime[1]) * 60
           stTime = stTime - int(offsetTime[2])
           enTime = enTime - int(offsetTime[0]) * 60 * 60
           enTime = enTime - int(offsetTime[1]) * 60
           enTime = enTime - int(offsetTime[2])
    print("New Start Time - "+str(stTime))
    print("New End Time - "+str(enTime))
    vextension = vfile.split(".")[2]
    vfilen = fileid + "_1." + vextension
    vfilenfinal = fileid + "." + vextension
    cfilenfinal = vfilenfinal
    vfilen = os.path.join(splitpath,vfilen)
    vfilenfinal = os.path.join(splitpath,vfilenfinal)
    if os.path.isfile(vfilenfinal):
       os.unlink(vfilenfinal)
    ffmpeg_extract_subclip(vfile, stTime, enTime, targetname=vfilen)
    mp = moviepy.editor
    video=mp.VideoFileClip(vfilen)
    vclip = video.subclip(0, 10)
    vwidth = vclip.w
    vheight = vclip.h
    basewidth = 0
    if vwidth < vheight:
       basewidth = vwidth
    else:
       basewidth = vheight
    paddingLeft = 50
    paddingTop = 120
    paddingRight = 50
    paddingBottom = 100
    img = Image.open("./watermark/watermark.png")
    wpercent = (basewidth/float(img.size[0]))
    wwidth = round(img.size[0]*0.1)
    wheight = round(img.size[1]*0.1)
    wht = float(img.size[0]/2)
    #hsize = int((wht*float(wpercent)))
    hsize = int((float(img.size[1])*float(wpercent)))
    #img = img.resize((basewidth,hsize), Image.ANTIALIAS)
    img.thumbnail((round(wwidth), round(wheight)), Image.ANTIALIAS)
    watermakersplit = os.path.join(splitpath,"watermark.png")
    img.save(watermakersplit)
    basewidth = basewidth
    hsize = hsize - paddingTop - paddingBottom
    watermark = (mp.ImageClip(watermakersplit)
                   .set_duration(video.duration)
                   .resize(width=round(wwidth),height=round(wheight))
                   .margin(left=paddingLeft, top=vheight-paddingBottom, opacity=.01)
                   .set_pos('right','bottom'))
    watermarked = mp.CompositeVideoClip([video,watermark])
    watermarked.subclip(0).write_videofile(vfilenfinal,codec=codecs[vfile.split(".")[2].upper()], logger=my_logger)
    vfilesadded[cfilenfinal] = 1
    video.close
    del video
    gc.collect()
    os.remove(vfilen)
    return True


def videoprocess(fields,ended,counter,vdata,vfile,splitpath,codecs,fileid,id,symbol,offsettime,prerolltime,postrolltime,start,end):
    fileid = fileid.split(".")[0]
    global vfilesadded
    headercount = 0
    startTime = "00:00:00"
    endTime = "00:00:00"
    header1 = ""
    header2 = ""
    for header in fields:
        if header.upper() == "STARTED (ELAPSED)":
           header1 = header
        if header.upper() == "ENDED (ELAPSED)":
           header2 = header
        if header.upper() == "STARTED FULFILLMENT (TIME ELAPSED)":
           header1 = header
        if header.upper() == "ENDED FULFILLMENT (TIME ELAPSED)":
           header2 = header
        if header.upper() == "STARTED FULFILLMENT(TIME ELAPSED)":
           header1 = header
        if header.upper() == "ENDED FULFILLMENT(TIME ELAPSED)":
           header2 = header
        headercount = headercount + 1
    startTime = vdata[header1]
    endTime = vdata[header2]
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
       if (counter == 0):
           prerollTime =  prerolltime.split(":")
           stTime = stTime - int(prerollTime[0]) * 60 * 60
           stTime = stTime - int(prerollTime[1]) * 60
           stTime = stTime - int(prerollTime[2])
    if bool(postrolltime) == True:
       if (ended == 1):
           postrollTime =  postrolltime.split(":")
           enTime = enTime + int(postrollTime[0]) * 60 * 60
           enTime = enTime + int(postrollTime[1]) * 60
           enTime = enTime + int(postrollTime[2])
    if bool(offsettime) == True:
       offsetTime =  offsettime.split(":")
       if (symbol == "+"):
           stTime = stTime + int(offsetTime[0]) * 60 * 60
           stTime = stTime + int(offsetTime[1]) * 60
           stTime = stTime + int(offsetTime[2])
           enTime = enTime + int(offsetTime[0]) * 60 * 60
           enTime = enTime + int(offsetTime[1]) * 60
           enTime = enTime + int(offsetTime[2])
       if (symbol == "-"):
           stTime = stTime - int(offsetTime[0]) * 60 * 60
           stTime = stTime - int(offsetTime[1]) * 60
           stTime = stTime - int(offsetTime[2])
           enTime = enTime - int(offsetTime[0]) * 60 * 60
           enTime = enTime - int(offsetTime[1]) * 60
           enTime = enTime - int(offsetTime[2])
    print("New Start Time - "+str(stTime))
    print("New End Time - "+str(stTime))
    vextension = vfile.split(".")[2]
    vfilen = fileid + "_1." + vextension
    vfilenfinal = fileid + "." + vextension
    cfilenfinal = vfilenfinal
    vfilen = os.path.join(splitpath,vfilen)
    vfilenfinal = os.path.join(splitpath,vfilenfinal)
    if os.path.isfile(vfilenfinal):
       os.unlink(vfilenfinal)
    ffmpeg_extract_subclip(vfile, stTime, enTime, targetname=vfilen)
    mp = moviepy.editor
    video=mp.VideoFileClip(vfilen)
    vclip = video.subclip(0, 10)
    vwidth = vclip.w
    vheight = vclip.h
    basewidth = 0
    if vwidth < vheight:
       basewidth = vwidth
    else:
       basewidth = vheight
    paddingLeft = 50
    paddingTop = 120
    paddingRight = 50
    paddingBottom = 100
    img = Image.open("./watermark/watermark.png")
    wpercent = (basewidth/float(img.size[0]))
    wwidth = round(img.size[0]*0.1)
    wheight = round(img.size[1]*0.1)
    wht = float(img.size[0]/2)
    #hsize = int((wht*float(wpercent)))
    hsize = int((float(img.size[1])*float(wpercent)))
    #img = img.resize((basewidth,hsize), Image.ANTIALIAS)
    img.thumbnail((round(wwidth), round(wheight)), Image.ANTIALIAS)
    watermakersplit = os.path.join(splitpath,"watermark.png")
    img.save(watermakersplit)
    basewidth = basewidth
    hsize = hsize - paddingTop - paddingBottom
    watermark = (mp.ImageClip(watermakersplit)
                   .set_duration(video.duration)
                   .resize(width=round(wwidth),height=round(wheight))
                   .margin(left=paddingLeft, top=vheight-paddingBottom, opacity=.01)
                   .set_pos('right','bottom'))
    watermarked = mp.CompositeVideoClip([video,watermark])
    watermarked.subclip(0).write_videofile(vfilenfinal,codec=codecs[vfile.split(".")[2].upper()], logger=my_logger)
    vfilesadded[cfilenfinal] = 1
    del video
    gc.collect()
    os.remove(vfilen)
    return True


@app.route('/downloadZip', methods=['GET', 'POST'])
def downloadZip():
    return send_file(session['zipfile'], as_attachment=True)

@app.route('/zipFiles', methods=['GET', 'POST'])
def zipFiles():
    if request.method == 'POST':
       files = request.get_json(force=True)["sfile"]
       sfile = files.split("||")
       tfile = request.get_json(force=True)["tfile"]
       spath = request.get_json(force=True)["splitpath"]
       zippfile = os.path.join(spath,tfile + ".zip")
       compression = zipfile.ZIP_DEFLATED
       zf = zipfile.ZipFile(zippfile,"w")
       try:
          scount = 0
          for file in sfile:
            zipsfile = os.path.join(spath,sfile[scount])
            zf.write(zipsfile, sfile[scount], compress_type=compression)
            scount = scount+1
       except FileNotFoundError:
          jsonreturn = {}
          jsonreturn["file"] = ""
          jsonreturn["error"] = "Error cannot able to download"
          return jsonify(jsonreturn)
       finally:
          zf.close()
          jsonreturn = {}
          jsonreturn["file"] = zippfile
          jsonreturn["error"] = ""
          session['zipfile'] = zippfile
          return jsonify(jsonreturn)


def rmdir(directory):
    directory = Path(directory)
    for item in directory.iterdir():
        if item.is_dir():
            rmdir(item)
        else:
            item.unlink()
    directory.rmdir()

class MyBarLogger(ProgressBarLogger):
    def callback(self, **changes):
        # Every time the logger message is updated, this function is called with
        # the `changes` dictionary of the form `parameter: new value`.
        for (parameter, value) in changes.items():
            print ('Parameter %s is now %s' % (parameter, value))
    def bars_callback(self, bar, attr, value,old_value=None):
        # Every time the logger progress is updated, this function is called
        percentage = (value / self.bars[bar]['total']) * 100
        #print(percentage)
        global completedstatus
        completedstatus = percentage;

my_logger = MyBarLogger()

if __name__ == '__main__':
    app.run(host='0.0.0.0',port=5000,debug=True)
