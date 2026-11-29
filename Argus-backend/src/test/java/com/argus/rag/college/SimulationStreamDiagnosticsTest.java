package com.argus.rag.college;

import com.argus.rag.auth.CurrentUserService;
import com.argus.rag.common.exception.BusinessException;
import com.argus.rag.college.DeepSeekSimulationController.PracticeSimulateRequest;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

class SimulationStreamDiagnosticsTest {
 private final ObjectMapper json=new ObjectMapper();
 private PracticeSimulateRequest request(String mode){return new PracticeSimulateRequest("霍尔效应","观察磁感应强度",null,null,mode,null);}
 @Test void legacyAndCustomModelsReceiveCompatibleParameters() throws Exception {
  var p=new DeepSeekProperties();p.setSimulationModel("deepseek-chat");p.setSimulationDeepModel("deepseek-reasoner");
  var service=new DeepSeekSimulationService(p,json);var fast=service.payload("goal",null,"fast");var deep=service.payload("goal",null,"deep");
  assertEquals("deepseek-chat",fast.get("model"));assertEquals(0.3,fast.get("temperature"));assertFalse(fast.containsKey("thinking"));assertFalse(fast.containsKey("reasoning_effort"));
  assertEquals("deepseek-reasoner",deep.get("model"));assertFalse(deep.containsKey("temperature"));assertFalse(deep.containsKey("thinking"));
  assertThrows(BusinessException.class,()->service.payload("goal","data:image/png;base64,fixture","fast"));
  p.setSimulationModel("custom-text-model");assertFalse(service.payload("goal",null,"fast").containsKey("thinking"));
 }
 @Test void officialThinkingCanBeExplicitlyDisabledForCompatibleGateways() throws Exception {
  var p=new DeepSeekProperties();p.setSimulationThinkingParametersEnabled(false);var s=new DeepSeekSimulationService(p,json);
  assertFalse(s.payload("goal",null,"deep").containsKey("thinking"));assertEquals("deepseek-v4-pro",s.payload("goal",null,"deep").get("model"));
 }
 @Test void mvcSendsAntiBufferingHeadersEvenWhenKeyIsMissing() throws Exception {
  var mvc=MockMvcBuilders.standaloneSetup(new DeepSeekSimulationController(mock(CurrentUserService.class),new DeepSeekSimulationService(new DeepSeekProperties(),json))).build();
  var result=mvc.perform(post("/api/college/practice/simulate-stream").contentType(MediaType.APPLICATION_JSON).content(json.writeValueAsBytes(request("fast")))).andExpect(org.springframework.test.web.servlet.result.MockMvcResultMatchers.request().asyncStarted()).andReturn();
  mvc.perform(asyncDispatch(result)).andExpect(status().isOk()).andExpect(header().string("X-Accel-Buffering","no")).andExpect(header().string("Cache-Control","no-cache, no-transform")).andExpect(content().string(org.hamcrest.Matchers.containsString("DEEPSEEK_API_KEY")));
 }
 @Test void upstreamHttpStatusIsVisibleWithoutLeakingCredential() throws Exception {
  var server=HttpServer.create(new InetSocketAddress("127.0.0.1",0),0);var calls=new AtomicInteger();
  server.createContext("/chat/completions",x->{x.getRequestBody().readAllBytes();int code=new int[]{400,401,402,429,503}[calls.getAndIncrement()];byte[] body="{\"error\":{\"message\":\"fixture credential redaction-check\"}}".getBytes(StandardCharsets.UTF_8);x.sendResponseHeaders(code,body.length);x.getResponseBody().write(body);x.close();});server.start();
  try {var p=new DeepSeekProperties();p.setApiKey("redaction-check");p.setBaseUrl("http://127.0.0.1:"+server.getAddress().getPort());var s=new DeepSeekSimulationService(p,json);
   for(int code:new int[]{400,401,402,429,503}){var e=s.simulate(request("fast")).filter(v->"error".equals(v.event())).next().block(Duration.ofSeconds(5));assertNotNull(e);String message=e.data().get("message").toString();assertTrue(message.contains("HTTP "+code));assertFalse(message.contains(p.getApiKey()));}
  } finally {server.stop(0);}
 }
 @Test void reasoningProducesStatusWithoutExposingThoughtAndDoneHasSelectedModel() throws Exception {
  var server=HttpServer.create(new InetSocketAddress("127.0.0.1",0),0);
  server.createContext("/chat/completions",x->{x.getRequestBody().readAllBytes();x.getResponseHeaders().set("Content-Type","text/event-stream");x.sendResponseHeaders(200,0);String content="data: {\"choices\":[{\"delta\":{\"reasoning_content\":\"private reasoning fixture\"}}]}\n\ndata: {\"choices\":[{\"delta\":{\"content\":\"<html><svg></svg></html>\"},\"finish_reason\":\"stop\"}]}\n\ndata: [DONE]\n\n";x.getResponseBody().write(content.getBytes(StandardCharsets.UTF_8));x.close();});server.start();
  try {var p=new DeepSeekProperties();p.setApiKey("fixture");p.setBaseUrl("http://127.0.0.1:"+server.getAddress().getPort());var s=new DeepSeekSimulationService(p,json);var events=s.simulate(request("deep")).collectList().block(Duration.ofSeconds(5));assertNotNull(events);
   assertTrue(events.stream().anyMatch(e->"reasoning".equals(e.data().get("stage"))));assertFalse(events.toString().contains("private reasoning fixture"));assertTrue(events.stream().anyMatch(e->"done".equals(e.event())&&"deepseek-v4-pro".equals(e.data().get("usedModel"))));
  }finally{server.stop(0);}
 }
}
