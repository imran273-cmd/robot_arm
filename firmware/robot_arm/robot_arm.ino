// ACEBOTT QD022 | commissioning firmware | no movement on boot.
#include <Arduino.h>
#include <ESP32Servo.h>
Servo joint[4];
const int pins[4]={5,16,17,18};
// Conservative COMMAND bounds for initial bench test. Revise only after mechanical checks.
const int lo[4]={60,60,60,60}, hi[4]={120,120,120,120};
int pos[4]; bool armed=false;
char line[100]; size_t used=0; bool overflowed=false;
void reply(const char* tag) {
  Serial.printf("%s %d %d %d %d\n",tag,pos[0],pos[1],pos[2],pos[3]);
}
void process(char* cmd){
  if (!strcmp(cmd,"PING")){Serial.println("ACK PONG IQC3");return;}
  if (!strcmp(cmd,"STATUS")){if(armed)reply("ARMED");else Serial.println("DISARMED");return;}
  char op[12], extra; int t[4];
  if(sscanf(cmd,"%11s %d %d %d %d %c",op,&t[0],&t[1],&t[2],&t[3],&extra)!=5){Serial.println("ERR FORMAT");return;}
  for(int i=0;i<4;i++)if(t[i]<lo[i]||t[i]>hi[i]){Serial.println("ERR LIMIT");return;}
  if(!strcmp(op,"ARM")){
    if(armed){Serial.println("ERR ALREADY_ARMED");return;}
    // Operator must first support arm and place it at the matching taught pose.
    for(int i=0;i<4;i++){
      joint[i].setPeriodHertz(50); joint[i].attach(pins[i],1000,2000);
      if(!joint[i].attached()){Serial.println("ERR ATTACH");return;}
      pos[i]=t[i]; joint[i].write(pos[i]);
    }
    armed=true; delay(600); reply("ACK ARM"); return;
  }
  if(strcmp(op,"MOVE")){Serial.println("ERR COMMAND");return;}
  if(!armed){Serial.println("ERR NOT_ARMED");return;}
  // Interpolation in command space only; no collision detection or position feedback.
  bool changed;
  do {changed=false; for(int i=0;i<4;i++){if(pos[i]!=t[i]){pos[i]+=(pos[i]<t[i]?1:-1);joint[i].write(pos[i]);changed=true;}} if(changed)delay(35);}while(changed);
  delay(500); reply("ACK MOVE");
}
void setup(){Serial.begin(115200); Serial.println("READY IQC3 DISARMED");}
void loop(){while(Serial.available()) {char c=Serial.read(); if(c=='\r')continue; if(c=='\n'){if(overflowed)Serial.println("ERR LINE_TOO_LONG");else {line[used]='\0';if(used)process(line);}used=0;overflowed=false;}else if(used<sizeof(line)-1&&!overflowed){line[used++]=c;}else overflowed=true;}}
