package com.tech.ProjectBunk.Controller;

import java.util.HashMap;
import java.util.Map;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;

import com.tech.ProjectBunk.Service.AttendanceService.AttendanceAndTimetableDTO;

@RestController
@RequestMapping("/api/ai")
@CrossOrigin(origins = "http://localhost:3000")
public class ChatController {

    @Value("${ai.service.url}")
    private String pythonAiUrl;

    @Value("${ai.college.url:http://localhost:8000/v1/college-chat}")
    private String pythonCollegeAiUrl;

    @PostMapping("/chat")
    public ResponseEntity<?> handleAIChat(@RequestBody ChatRequest request) {
        try {
            RestTemplate restTemplate = new RestTemplate();

            // Set Content-Type: application/json header explicitly
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);

            // Build the student data map with snake_case keys to match Python's Pydantic
            // model:
            // StudentData expects: attendance, today_timetable, datewise_attendance
            AttendanceAndTimetableDTO dto = request.getStudentData();
            Map<String, Object> studentDataMap = new HashMap<>();
            studentDataMap.put("attendance", dto != null ? dto.getAttendance() : java.util.Collections.emptyList());
            studentDataMap.put("today_timetable",
                    dto != null ? dto.getTodayTimetable() : java.util.Collections.emptyList());
            studentDataMap.put("datewise_attendance",
                    dto != null ? dto.getDatewiseAttendance() : java.util.Collections.emptyList());

            // Build the outer payload with the 'data' key matching Python's
            // ChatRequest.data field
            Map<String, Object> payload = new HashMap<>();
            payload.put("message", request.getMessage());
            payload.put("data", studentDataMap);

            HttpEntity<Map<String, Object>> entity = new HttpEntity<>(payload, headers);
            ResponseEntity<Map> response = restTemplate.postForEntity(pythonAiUrl, entity, Map.class);

            return ResponseEntity.ok(response.getBody());
        } catch (Exception e) {
            return ResponseEntity.internalServerError().body("AI Service Error: " + e.getMessage());
        }
    }

    public static class ChatRequest {
        private String message;
        private AttendanceAndTimetableDTO studentData;

        public String getMessage() {
            return message;
        }

        public void setMessage(String message) {
            this.message = message;
        }

        public AttendanceAndTimetableDTO getStudentData() {
            return studentData;
        }

        public void setStudentData(AttendanceAndTimetableDTO studentData) {
            this.studentData = studentData;
        }
    }

    @PostMapping("/college-chat")
    public ResponseEntity<?> handleCollegeChat(@RequestBody CollegeChatRequest request) {
        try {
            RestTemplate restTemplate = new RestTemplate();

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);

            Map<String, Object> payload = new HashMap<>();
            payload.put("message", request.getMessage());

            HttpEntity<Map<String, Object>> entity = new HttpEntity<>(payload, headers);
            ResponseEntity<Map> response = restTemplate.postForEntity(pythonCollegeAiUrl, entity, Map.class);

            return ResponseEntity.ok(response.getBody());
        } catch (Exception e) {
            e.printStackTrace();
            return ResponseEntity.internalServerError().body("College AI Service Error: " + e.getMessage());
        }
    }

    public static class CollegeChatRequest {
        private String message;

        public String getMessage() {
            return message;
        }

        public void setMessage(String message) {
            this.message = message;
        }
    }
}