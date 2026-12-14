import subprocess
import re`r`nimport osquests
import json
import re`r`nimport os


inpu = input("Please enter the url: ")
unFilter = subprocess.run(["curl", "-L", inpu], capture_output= True, text= True, encoding="utf-8") 
text = unFilter.stdout
findthings = ["h1", "h2", "h3", "h4", "h5", "h6", "a "]
dumthings = ["<img"]
foundthings = []
headers = []
imagetxt = []
links = []
phoneEmail = []
i = 0
temp = 0
ttext = text
while i < len(findthings):
    if ttext.find("<"+findthings[i]) != -1:
        foundthings.append(ttext[ttext.find("<" + findthings[i]): ttext.find("</"+findthings[i].strip())])
        ttext = ttext[ttext.find("</"+findthings[i].strip()):]
        ttext = ttext[ttext.find(">"):]
        temp = temp + 1 
    else:
        i = i + 1
        ttext = text
i = 0
ttext = text
temp = ""
while i < len(dumthings):
    if ttext.find(dumthings[i]) != -1:
        temp = ttext[ttext.find(dumthings[i]):]
        temp = temp.find('>') + 1 + ttext.find(dumthings[i])        
        foundthings.append(ttext[ttext.find(dumthings[i]):temp])
        ttext = ttext[temp:]
    else:
        i = i + 1
        ttext = text
#print(foundthings)
i = 0
temp = ""
for temp in foundthings:
    if temp[1:2] == "h":
        i = temp.find(">") + 1
        temp = temp[i:]
        headers.append(temp)
        temp = ""
    elif temp[1:2] == "a":
        i = temp.find(">") + 1
        temp = temp[i:]
        if temp[0:4] != "<img":
            links.append(temp)
        temp = ""
    elif temp[1:2] == "i":
            if temp.find("alt=") == -1:
                imagetxt.append("Image With No Alt Text")
            else:

                i = temp.find("alt=") + 5
                temp = temp[i:len(temp)-1]
                imagetxt.append(temp)
            temp = ""
llmStuff = ""
for i in foundthings:
    llmStuff = llmStuff + "  " + i
#print(llmStuff)
phone = re.findall("\(?[0-9]{3}\)?[ .-]?[0-9]{3}[ .-]?[0-9]{4}", text)
email = re.findall("[a-zA-Z0-9]+@[a-zA-Z0-9]+\.[a-zA-Z]+", text)
phoneEmail = phone + email

# tehse two clean anything that shouldnt have gotten past (any weird html that makes it through)
temp = []
for i in links:
    if i.find("<") != -1 or i.find(">") != -1:
        i = i
    else:
        temp.append(i.strip())
links = temp
temp = []
for i in headers:
    if i.find("<") != -1 or i.find(">") != -1:
        i = i
    else:
        temp.append(i.strip())
headers = temp

wordCount = subprocess.run(["wsl","wc", "-w"],input = text, capture_output= True, text= True, encoding="utf-8")
wordCount = wordCount.stdout.strip()
temp = []
words = "\n".join(text.split())
commonWords = subprocess.run(["wsl", "sort", "|","uniq", "-c", "|", "sort", "-nr"], input = words, text = True, capture_output= True, encoding="utf-8")
commonWords = commonWords.stdout.strip().splitlines()
for i in commonWords:
    if i.find("<") != -1 or i.find(">") != -1 or i.find("=") != -1 or i.find("&amp") != -1:
        i = i
    else:
        temp.append(i.strip())
commonWords = temp
llmStuff = llmStuff + "Top 10 Words:"
x = 0
# while x < 10:
#     llmStuff = llmStuff + commonWords[x]
#     x = x + 1
#print(llmStuff)

Fpromt = "The following text is extracted and summarized from a url, please summarize it in sentence format in 100 words or less:"

#the following code was from the website and NOT created by me
response = requests.post(
  url="https://openrouter.ai/api/v1/chat/completions",
  headers={
    "Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"],
    "Content-Type": "application/json",
  },
  data=json.dumps({
    "model": "nvidia/nemotron-3-ultra-550b-a55b:free",
    "messages": [
        {
          "role": "user",
          "content":  Fpromt + llmStuff 
        }
      ],
    "reasoning": {"enabled": True}
  })
)
response = response.json()
response = response['choices'][0]['message']
response = response['content']
#end of all at
x = 0
print("---Summary---")
print("Word Count:")
print(wordCount)
print("HEADERS:")
for i in headers:
    print("- "+i)
print("Links:")
for i in links:
    print("- "+i)
print("Emails + Phone #s:")
for i in phoneEmail:
    if i != "":
        print("-"+i)
    else:
        print("- None")
print("Image Alt text:")
for i in imagetxt:
    print("- "+i)
print("Top 10 common words:")
while x < 10:
    print(commonWords[x])
    x = x + 1
print("LLM Summary:")
print(response)