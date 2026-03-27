# app/aws/deployment_manager.py
import boto3
import json
import logging
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)

class AWSDeploymentManager:
    def __init__(self, config):
        self.config = config
        self.ec2_client = boto3.client('ec2')
        self.elb_client = boto3.client('elbv2')
        self.cloudformation = boto3.client('cloudformation')
        
    def deploy(self):
        """Deploy simulation platform to AWS"""
        try:
            deployment_results = {}
            
            # Create VPC
            vpc_id = self._create_vpc()
            deployment_results['vpc_id'] = vpc_id
            
            # Create subnets
            subnets = self._create_subnets(vpc_id)
            deployment_results['subnets'] = subnets
            
            # Create security groups
            security_group = self._create_security_groups(vpc_id)
            deployment_results['security_group'] = security_group
            
            # Launch EC2 instances
            instances = self._launch_instances(subnets, security_group)
            deployment_results['instances'] = instances
            
            # Configure load balancer
            load_balancer = self._configure_load_balancer(subnets, security_group, instances)
            deployment_results['load_balancer'] = load_balancer
            
            # Deploy application
            self._deploy_application(instances)
            
            return deployment_results
            
        except ClientError as e:
            logger.error(f"AWS deployment error: {str(e)}")
            raise
    
    def _create_vpc(self):
        """Create VPC for the application"""
        try:
            response = self.ec2_client.create_vpc(
                CidrBlock='10.0.0.0/16',
                TagSpecifications=[{
                    'ResourceType': 'vpc',
                    'Tags': [{'Key': 'Name', 'Value': 'network-simulator-vpc'}]
                }]
            )
            
            vpc_id = response['Vpc']['VpcId']
            
            # Enable DNS support
            self.ec2_client.modify_vpc_attribute(
                VpcId=vpc_id,
                EnableDnsSupport={'Value': True}
            )
            
            self.ec2_client.modify_vpc_attribute(
                VpcId=vpc_id,
                EnableDnsHostnames={'Value': True}
            )
            
            return vpc_id
            
        except ClientError as e:
            logger.error(f"VPC creation error: {str(e)}")
            raise
    
    def _create_subnets(self, vpc_id):
        """Create public and private subnets"""
        subnets = []
        
        # Create public subnets in different availability zones
        azs = ['us-east-1a', 'us-east-1b']
        
        for i, az in enumerate(azs):
            subnet = self.ec2_client.create_subnet(
                VpcId=vpc_id,
                CidrBlock=f'10.0.{i}.0/24',
                AvailabilityZone=az,
                TagSpecifications=[{
                    'ResourceType': 'subnet',
                    'Tags': [{'Key': 'Name', 'Value': f'public-subnet-{i+1}'}]
                }]
            )
            
            # Enable auto-assign public IP
            self.ec2_client.modify_subnet_attribute(
                SubnetId=subnet['Subnet']['SubnetId'],
                MapPublicIpOnLaunch={'Value': True}
            )
            
            subnets.append(subnet['Subnet']['SubnetId'])
        
        return subnets
    
    def _create_security_groups(self, vpc_id):
        """Create security groups for EC2 instances"""
        try:
            security_group = self.ec2_client.create_security_group(
                GroupName='network-simulator-sg',
                Description='Security group for network simulator',
                VpcId=vpc_id,
                TagSpecifications=[{
                    'ResourceType': 'security-group',
                    'Tags': [{'Key': 'Name', 'Value': 'network-simulator-sg'}]
                }]
            )
            
            sg_id = security_group['GroupId']
            
            # Add inbound rules
            self.ec2_client.authorize_security_group_ingress(
                GroupId=sg_id,
                IpPermissions=[
                    {
                        'IpProtocol': 'tcp',
                        'FromPort': 22,
                        'ToPort': 22,
                        'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                    },
                    {
                        'IpProtocol': 'tcp',
                        'FromPort': 80,
                        'ToPort': 80,
                        'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                    },
                    {
                        'IpProtocol': 'tcp',
                        'FromPort': 443,
                        'ToPort': 443,
                        'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                    },
                    {
                        'IpProtocol': 'tcp',
                        'FromPort': 5000,
                        'ToPort': 5000,
                        'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                    }
                ]
            )
            
            return sg_id
            
        except ClientError as e:
            logger.error(f"Security group creation error: {str(e)}")
            raise
    
    def _launch_instances(self, subnets, security_group):
        """Launch EC2 instances for the application"""
        instances = []
        
        try:
            # Launch 2 instances for high availability
            for i, subnet in enumerate(subnets[:2]):
                response = self.ec2_client.run_instances(
                    ImageId='ami-0c55b159cbfafe1f0',  # Amazon Linux 2
                    InstanceType='t3.micro',
                    MinCount=1,
                    MaxCount=1,
                    SubnetId=subnet,
                    SecurityGroupIds=[security_group],
                    KeyName=self.config.get('key_name', 'default'),
                    TagSpecifications=[{
                        'ResourceType': 'instance',
                        'Tags': [
                            {'Key': 'Name', 'Value': f'simulator-instance-{i+1}'},
                            {'Key': 'Environment', 'Value': 'production'}
                        ]
                    }],
                    UserData=self._get_user_data_script()
                )
                
                instance_id = response['Instances'][0]['InstanceId']
                instances.append(instance_id)
                
                logger.info(f"Launched instance: {instance_id}")
            
            return instances
            
        except ClientError as e:
            logger.error(f"Instance launch error: {str(e)}")
            raise
    
    def _configure_load_balancer(self, subnets, security_group, instances):
        """Configure Application Load Balancer"""
        try:
            # Create target group
            target_group = self.elb_client.create_target_group(
                Name='simulator-tg',
                Protocol='HTTP',
                Port=5000,
                VpcId=self._get_vpc_id_from_subnet(subnets[0]),
                HealthCheckProtocol='HTTP',
                HealthCheckPath='/health',
                HealthCheckIntervalSeconds=30,
                HealthCheckTimeoutSeconds=5,
                HealthyThresholdCount=2,
                UnhealthyThresholdCount=2
            )
            
            target_group_arn = target_group['TargetGroups'][0]['TargetGroupArn']
            
            # Register targets
            for instance_id in instances:
                self.elb_client.register_targets(
                    TargetGroupArn=target_group_arn,
                    Targets=[{'Id': instance_id, 'Port': 5000}]
                )
            
            # Create load balancer
            load_balancer = self.elb_client.create_load_balancer(
                Name='simulator-alb',
                Subnets=subnets,
                SecurityGroups=[security_group],
                Scheme='internet-facing',
                Type='application',
                IpAddressType='ipv4',
                Tags=[{'Key': 'Name', 'Value': 'network-simulator-alb'}]
            )
            
            lb_arn = load_balancer['LoadBalancers'][0]['LoadBalancerArn']
            
            # Create listener
            self.elb_client.create_listener(
                LoadBalancerArn=lb_arn,
                Protocol='HTTP',
                Port=80,
                DefaultActions=[
                    {
                        'Type': 'forward',
                        'TargetGroupArn': target_group_arn
                    }
                ]
            )
            
            # Wait for load balancer to be active
            waiter = self.elb_client.get_waiter('load_balancer_available')
            waiter.wait(LoadBalancerArns=[lb_arn])
            
            return {
                'load_balancer_arn': lb_arn,
                'target_group_arn': target_group_arn,
                'dns_name': load_balancer['LoadBalancers'][0]['DNSName']
            }
            
        except ClientError as e:
            logger.error(f"Load balancer configuration error: {str(e)}")
            raise
    
    def _deploy_application(self, instances):
        """Deploy the application to EC2 instances"""
        # In production, this would use SSM or CodeDeploy
        # For now, we'll just log the deployment step
        logger.info(f"Deploying application to instances: {instances}")
        
        # Example deployment script that would be run via SSM
        deployment_commands = [
            "sudo yum update -y",
            "sudo yum install -y python3-pip git",
            "git clone https://github.com/your-repo/network-simulator.git /opt/network-simulator",
            "cd /opt/network-simulator",
            "pip3 install -r requirements.txt",
            "sudo systemctl restart gunicorn"
        ]
        
        return deployment_commands
    
    def _get_user_data_script(self):
        """User data script for EC2 instances"""
        return """#!/bin/bash
# Install Python and dependencies
yum update -y
yum install -y python3-pip git

# Clone application
git clone https://github.com/your-repo/network-simulator.git /opt/network-simulator
cd /opt/network-simulator

# Install requirements
pip3 install -r requirements.txt

# Create systemd service
cat > /etc/systemd/system/gunicorn.service << EOF
[Unit]
Description=Gunicorn instance to serve network simulator
After=network.target

[Service]
User=ec2-user
Group=ec2-user
WorkingDirectory=/opt/network-simulator
Environment="PATH=/usr/local/bin:/usr/bin:/bin"
ExecStart=/usr/local/bin/gunicorn --workers 3 --bind 0.0.0.0:5000 app:app

[Install]
WantedBy=multi-user.target
EOF

# Start service
systemctl daemon-reload
systemctl start gunicorn
systemctl enable gunicorn
"""
    
    def _get_vpc_id_from_subnet(self, subnet_id):
        """Get VPC ID from subnet ID"""
        response = self.ec2_client.describe_subnets(SubnetIds=[subnet_id])
        return response['Subnets'][0]['VpcId']