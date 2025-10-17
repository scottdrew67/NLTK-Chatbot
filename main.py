#import from library
from nltk.chat.util import Chat, reflections

pairs =  [
    ["My name is (.*)",  ["Hi %1"]],
    ['(hi|hello|hey|hola|salut)', ['hey there', 'hi there', 'hola amigo']],
    ["(.*) in (.*) is fun", ["yes, %1 in %2 is very fun."]],
    ["(.*)(location|city) ?", ["Killarney, Ireland"]],
    ["(.*) created you?", ["Scott Drew did using nltk"]],
    ["how is the weather in (.*)", ["The weather in %1 is amazing as always"]],
    ["(.*)help(.*)", ["Yes, i can help you with this"]],
    ["(.*)your name(.*)", ["My name is Bradley"]]
]

chat = Chat(pairs, reflections)
chat.converse()