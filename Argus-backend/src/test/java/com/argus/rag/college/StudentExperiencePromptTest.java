package com.argus.rag.college;
import com.argus.rag.auth.CurrentUserService;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import org.springframework.ai.chat.model.*;
import org.springframework.ai.chat.messages.AssistantMessage;
import org.springframework.ai.chat.prompt.Prompt;
import org.springframework.test.util.ReflectionTestUtils;
import org.mockito.ArgumentCaptor;
import java.util.List;
import static org.mockito.Mockito.*;
import static org.junit.jupiter.api.Assertions.*;
class StudentExperiencePromptTest {
 @Test void shortTopicUsesGeneralKnowledgeAndCannotClaimLectureQuotes()throws Exception{
  for(String source:List.of("中值定理","")){
   var model=mock(ChatModel.class);var controller=new TaskController(mock(CurrentUserService.class),model,new ObjectMapper());
   ReflectionTestUtils.setField(controller,"skills",new ModuleSkillPromptRegistry());
   when(model.call(any(Prompt.class))).thenReturn(new ChatResponse(List.of(new Generation(new AssistantMessage("{\"answer\":\"概念讲解\",\"quotes\":[\"中值定理\"]}")))));
   var result=controller.run("reading",new TaskController.Task("请讲解中值定理",source,null)).data();
   assertTrue(result.path("quotes").isEmpty());assertTrue(result.path("answer").asText().contains("以上为通用知识讲解"));
   var prompt=ArgumentCaptor.forClass(Prompt.class);verify(model).call(prompt.capture());
   String system=prompt.getValue().getInstructions().getFirst().getText();assertTrue(system.contains("2道检验题"));assertTrue(system.contains("不要仅以找不到原句拒答"));
  }
 }
 @Test void careerAllowsUnverifiedBackgroundWithoutBlockingOnEvidence()throws Exception{
  var model=mock(ChatModel.class);var controller=new TaskController(mock(CurrentUserService.class),model,new ObjectMapper());
  ReflectionTestUtils.setField(controller,"skills",new ModuleSkillPromptRegistry());
  when(model.call(any(Prompt.class))).thenReturn(new ChatResponse(List.of(new Generation(new AssistantMessage("{\"answer\":\"建议\",\"quotes\":[]}")))));
  controller.run("career",new TaskController.Task("目标：数据分析实习","我学过统计，参与问卷整理。",null));
  var prompt=ArgumentCaptor.forClass(Prompt.class);verify(model).call(prompt.capture());String system=prompt.getValue().getInstructions().getFirst().getText();assertTrue(system.contains("自述不等于已核验证明"));assertTrue(system.contains("3条可立即执行建议"));
 }
}
