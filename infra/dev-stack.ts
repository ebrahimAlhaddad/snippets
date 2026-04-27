    // implementation sanitized for privacy 


export class LlmnftDevStack extends Stack {
  constructor(scope: Construct, id: string, props?: StackProps) {
    super(scope, id, props);
    

    // #########################################################
    // VPC, ECS CLUSTER
    // #########################################################
    // 1. VPC
    const vpc = new ec2.Vpc(this, 'Vpc', { maxAzs: 2 });
    // 2. ECS Cluster
    const cluster = new ecs.Cluster(this, 'EcsCluster', { vpc });

    // #########################################################
    // REDIS
    // #########################################################  
    

    // 2. Cache Subnet Group for Redis nodes
    const subnetGroup = new elasticache.CfnSubnetGroup(this, 'RedisSubnetGroupDev', {
      description: 'Subnet group for Redis',
      subnetIds: vpc.selectSubnets({ subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS }).subnetIds,
      cacheSubnetGroupName: 'llmnft-redis-subnet-group',
    });
    // 1. Security Group
    const redisSG = new ec2.SecurityGroup(this, 'RedisSGDev', {
      vpc,
      description: 'Allow ECS to access Redis Replication Group',
    });

    // 3. Redis Replication Group (primary + one replica) with failover
    const redisRG = new elasticache.CfnReplicationGroup(this, 'RedisReplicationGroupDev', {
      replicationGroupDescription: 'Highly available Redis for FastAPI ECS',
      engine: 'redis',
      cacheNodeType: 'cache.t3.micro',
      numNodeGroups: 1,                    // cluster-mode disabled
      replicasPerNodeGroup: 1,            
      automaticFailoverEnabled: true,
      // clusterMode: 'enabled',
      cacheSubnetGroupName: subnetGroup.cacheSubnetGroupName!,
      securityGroupIds: [redisSG.securityGroupId],
    });
    // Ensure Redis Replication Group waits for subnet group
    redisRG.node.addDependency(subnetGroup);

    // #########################################################
    // RDS
    // #########################################################
    // 1. RDS Instance
    const dbInstance = new rds.DatabaseInstance(this, 'PostgresDB', {
      engine: rds.DatabaseInstanceEngine.postgres({ version: rds.PostgresEngineVersion.VER_13 }),
      instanceType: ec2.InstanceType.of(ec2.InstanceClass.BURSTABLE3, ec2.InstanceSize.MICRO),
      vpc,
      vpcSubnets: { subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS },
    // implementation sanitized for privacy 
    databaseName: 'postgres',
      port: 8002,
      publiclyAccessible: false,
      maxAllocatedStorage: 150,      // max storage to autoscale to (optional)
      removalPolicy: RemovalPolicy.DESTROY,
    });

    // #########################################################
    // DynamoDB
    // #########################################################
    // 1 DynamoDB Table
    const chatHistoryTable = new dynamodb.Table(this, 'ChatHistoryTableDev', {
    // implementation sanitized for privacy 
    // implementation sanitized for privacy 
    removalPolicy: RemovalPolicy.DESTROY,
    });

    // #########################################################
    // FARGATE SERVICE
    // #########################################################
    // 1. Fargate Service
    const fastApiService = new ecs_patterns.ApplicationLoadBalancedFargateService(this, 'FastApiDevService', {
      cluster,
      cpu: 256,
      memoryLimitMiB: 512,
      desiredCount: 1,
      publicLoadBalancer: true,
      taskImageOptions: {
    // implementation sanitized for privacy 
    // implementation sanitized for privacy 
    environment: {
          MAX_TOOL_CALLS: '2',
    // implementation sanitized for privacy 
    // implementation sanitized for privacy 
    // implementation sanitized for privacy 
    BACKEND_PORT: '8001', 
          POSTGRES_DB: 'postgres',
          POSTGRES_HOST: dbInstance.dbInstanceEndpointAddress,
          POSTGRES_PORT: dbInstance.dbInstanceEndpointPort.toString(),
    // implementation sanitized for privacy 
    // implementation sanitized for privacy 
    DYNAMO_TABLE_NAME: chatHistoryTable.tableName,
          REDIS_HOST: redisRG.attrPrimaryEndPointAddress,
          REDIS_PORT: redisRG.attrPrimaryEndPointPort,
          REDIS_TTL: '60',
          REDIS_TIMEOUT: '45',
        },
        secrets: {
          ANTHROPIC_API_KEY: ecs.Secret.fromSecretsManager(
    // implementation sanitized for privacy 
          )
        },
      },
    });
    // 2. Auto scale task count
    const scalable = fastApiService.service.autoScaleTaskCount({
      minCapacity: 1,
      maxCapacity: 10,
    });
    scalable.scaleOnCpuUtilization('CpuScaling', {
      targetUtilizationPercent: 70,
      scaleInCooldown: cdk.Duration.seconds(60),
      scaleOutCooldown: cdk.Duration.seconds(60),
    });
    
    // Allow HTTPS traffic to the load balancer
    // implementation sanitized for privacy 
    
    // IAM roles
    // implementation sanitized for privacy 

    // #########################################################
    // STITCH SERVICES TOGETHER
    // #########################################################
    // implementation sanitized for privacy 
    // implementation sanitized for privacy 

    // implementation sanitized for privacy 
    
    
  }
}
