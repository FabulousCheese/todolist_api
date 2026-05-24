pipeline {
    agent any

    stages {
        stage('安装依赖') {
            steps {
                sh 'pip install -r requirements.txt'
            }
        }

        stage('执行测试') {
            steps {
                sh 'python -m pytest testcase/ --alluredir=./report/temp --junitxml=./report/results.xml --clean-alluredir'
            }
            post {
                always {
                    junit 'report/results.xml'
                    allure includeProperties: false,
                          results: [[path: 'report/temp']]
                }
            }
        }
    }
}
