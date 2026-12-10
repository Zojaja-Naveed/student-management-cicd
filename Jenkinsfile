pipeline {
    agent any

    environment {
        APP_IMAGE = 'student-management-web'
        TEST_IMAGE = 'student-management-selenium'
        NOTIFY_EMAIL = 'zojaja.n.ch29@gmail.com'
    }

    stages {
        stage('1. Checkout') {
            steps {
                checkout scm
                echo 'Source code checked out from GitHub.'
            }
        }

        stage('2. Code Linting') {
            steps {
                sh '''
                    docker run --rm \
                    -v "$WORKSPACE:/src" \
                    -w /src python:3.12-slim \
                    sh -c "pip install ruff && ruff check app/"
                '''
            }
        }

        stage('3. Build Application') {
            steps {
                sh '''
                    docker run --rm \
                    -v "$WORKSPACE:/src" \
                    -w /src python:3.12-slim \
                    sh -c "pip install -r requirements.txt"
                '''
                sh 'docker build -t ${APP_IMAGE}:${BUILD_NUMBER} .'
            }
        }

        stage('4. Containerized Deployment') {
            steps {
                sh '''
                    docker compose up -d --build
                    docker compose ps
                '''
            }
        }

        stage('5. Selenium Testing') {
            steps {
                sh '''
                    mkdir -p reports
                    docker build -f Dockerfile.selenium \
                        -t ${TEST_IMAGE}:${BUILD_NUMBER} .

                    docker run --rm \
                        --network student-management-cicd_student-network \
                        -v "$WORKSPACE/reports:/reports" \
                        ${TEST_IMAGE}:${BUILD_NUMBER} \
                        pytest -v --junitxml=/reports/report.xml
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true,
                          testResults: 'reports/report.xml'
                    archiveArtifacts artifacts: 'reports/report.xml',
                                     allowEmptyArchive: true
                }
            }
        }
    }

    post {
        success {
            emailext(
                to: "${NOTIFY_EMAIL}",
                subject: "SUCCESS: ${JOB_NAME} #${BUILD_NUMBER}",
                body: """
                    Build: ${BUILD_NUMBER}
                    Status: SUCCESS
                    Jenkins: ${BUILD_URL}
                """,
                attachmentsPattern: 'reports/report.xml'
            )
        }
        failure {
            emailext(
                to: "${NOTIFY_EMAIL}",
                subject: "FAILED: ${JOB_NAME} #${BUILD_NUMBER}",
                body: """
                    Build: ${BUILD_NUMBER}
                    Status: FAILURE
                    Jenkins: ${BUILD_URL}
                """,
                attachmentsPattern: 'reports/report.xml'
            )
        }
    }
}
