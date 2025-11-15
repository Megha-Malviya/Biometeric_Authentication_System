import cv2
import numpy as np
import os

class BiometricSystem:
    def __init__(self, dataset_path='datasets'):
        self.dataset_path = dataset_path
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.labels = {}
        self.label_id = 0
        self.trained = False

        if not os.path.exists(self.dataset_path):
            os.makedirs(self.dataset_path)

        # Train model on initialization if datasets exist
        self.train_model()

    def capture_dataset(self, name, num_samples=50):
        cap = cv2.VideoCapture(0)
        count = 0
        user_path = os.path.join(self.dataset_path, name)

        if not os.path.exists(user_path):
            os.makedirs(user_path)

        print(f"Capturing {num_samples} samples for {name}...")

        while count < num_samples:
            ret, frame = cap.read()
            if not ret:
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)

            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                face_roi = gray[y:y+h, x:x+w]
                face_roi = cv2.resize(face_roi, (100, 100))

                img_path = os.path.join(user_path, f"{count}.jpg")
                cv2.imwrite(img_path, face_roi)
                count += 1

                cv2.putText(frame, f"Captured: {count}/{num_samples}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            cv2.imshow('Capturing Dataset', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()
        return count

    def train_model(self):
        faces = []
        ids = []

        for root, dirs, files in os.walk(self.dataset_path):
            for file in files:
                if file.endswith('.jpg'):
                    path = os.path.join(root, file)
                    label = os.path.basename(root)

                    if label not in self.labels:
                        self.labels[label] = self.label_id
                        self.label_id += 1

                    id_ = self.labels[label]

                    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
                    faces.append(img)
                    ids.append(id_)

        if len(faces) > 0:
            self.recognizer.train(faces, np.array(ids))
            self.trained = True
            return True
        return False

    def recognize_face(self, frame):
        if not self.trained:
            return None, "Model not trained"

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            face_roi = gray[y:y+h, x:x+w]
            face_roi = cv2.resize(face_roi, (100, 100))

            id_, confidence = self.recognizer.predict(face_roi)

            if confidence < 90:  # Lower confidence means better match (adjusted threshold)
                name = [k for k, v in self.labels.items() if v == id_][0]
                return name, confidence
            else:
                return "Unknown", confidence

        return None, "No face detected"

    def enroll_user(self, name, num_samples=50):
        count = self.capture_dataset(name, num_samples)
        if count > 0:
            self.train_model()
            return True, f"User {name} enrolled with {count} samples"
        return False, "Failed to capture dataset"

    def authenticate_user(self, frame):
        name, confidence = self.recognize_face(frame)
        if name and name != "Unknown":
            return True, f"Authentication successful for {name} (confidence: {confidence:.2f})"
        elif name == "Unknown":
            return False, "Face not recognized"
        else:
            return False, confidence
